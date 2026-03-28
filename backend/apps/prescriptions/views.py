"""Views for prescriptions app."""

from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count
from django.utils import timezone

from apps.accounts.permissions import IsPharmacistOrAdmin

from .models import PatientRecord, Prescription, PrescriptionItem, Dispensation
from .serializers import (
    PatientRecordSerializer,
    PatientRecordListSerializer,
    PrescriptionSerializer,
    PrescriptionListSerializer,
    PrescriptionItemSerializer,
    PrescriptionVerifySerializer,
    DispensationSerializer,
)


class PatientRecordViewSet(viewsets.ModelViewSet):
    """CRUD for patient records."""

    queryset = PatientRecord.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["gender"]
    search_fields = [
        "first_name", "last_name", "phone", "email", "insurance_id",
    ]
    ordering_fields = ["last_name", "created_at"]

    def get_serializer_class(self):
        if self.action == "list" and self.request.query_params.get("compact"):
            return PatientRecordListSerializer
        return PatientRecordSerializer


class PrescriptionViewSet(viewsets.ModelViewSet):
    """CRUD for prescriptions with verification workflow."""

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "patient"]
    search_fields = [
        "prescription_number", "patient__first_name",
        "patient__last_name", "prescriber_name",
    ]
    ordering_fields = ["date_prescribed", "date_received", "created_at"]

    def get_queryset(self):
        return (
            Prescription.objects
            .select_related("patient", "verified_by", "created_by")
            .prefetch_related("items__medicine")
            .annotate(item_count=Count("items"))
        )

    def get_serializer_class(self):
        if self.action == "list":
            return PrescriptionListSerializer
        return PrescriptionSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsPharmacistOrAdmin],
    )
    def verify(self, request, pk=None):
        """Pharmacist verifies a pending prescription."""
        prescription = self.get_object()
        if prescription.status != Prescription.Status.PENDING:
            return Response(
                {"error": "Only pending prescriptions can be verified."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ser = PrescriptionVerifySerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        prescription.status = Prescription.Status.VERIFIED
        prescription.verified_by = request.user
        prescription.verified_at = timezone.now()
        if ser.validated_data.get("notes"):
            prescription.notes = (
                prescription.notes + "\n" + ser.validated_data["notes"]
            ).strip()
        prescription.save()

        return Response(PrescriptionSerializer(prescription).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancel a prescription."""
        prescription = self.get_object()
        if prescription.status in (
            Prescription.Status.DISPENSED,
            Prescription.Status.CANCELLED,
        ):
            return Response(
                {"error": "Cannot cancel a dispensed or already cancelled prescription."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        prescription.status = Prescription.Status.CANCELLED
        prescription.save(update_fields=["status", "updated_at"])
        return Response(PrescriptionSerializer(prescription).data)


class PrescriptionItemViewSet(viewsets.ModelViewSet):
    """CRUD for individual prescription line items."""

    queryset = PrescriptionItem.objects.select_related(
        "prescription", "medicine"
    ).prefetch_related("dispensations")
    serializer_class = PrescriptionItemSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["prescription", "medicine", "is_dispensed"]


class DispensationViewSet(viewsets.ModelViewSet):
    """CRUD for dispensation records."""

    queryset = Dispensation.objects.select_related(
        "prescription_item__medicine",
        "prescription_item__prescription",
        "batch",
        "dispensed_by",
        "verified_by",
    ).all()
    serializer_class = DispensationSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["prescription_item", "dispensed_by"]
    ordering_fields = ["dispensed_at"]
    http_method_names = ["get", "post", "head"]

    def perform_create(self, serializer):
        serializer.save(dispensed_by=self.request.user)
