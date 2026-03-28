"""Views for medicines app."""

from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q

from .models import Manufacturer, MedicineCategory, Medicine, Dosage, DrugInteraction
from .serializers import (
    ManufacturerSerializer,
    ManufacturerListSerializer,
    MedicineCategorySerializer,
    MedicineSerializer,
    MedicineListSerializer,
    DosageSerializer,
    DrugInteractionSerializer,
    InteractionCheckSerializer,
)


class ManufacturerViewSet(viewsets.ModelViewSet):
    """CRUD for pharmaceutical manufacturers."""

    queryset = Manufacturer.objects.annotate(
        medicine_count=Count("medicines")
    )
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["is_active", "country"]
    search_fields = ["name", "contact_email"]
    ordering_fields = ["name", "created_at"]

    def get_serializer_class(self):
        if self.action == "list" and self.request.query_params.get("compact"):
            return ManufacturerListSerializer
        return ManufacturerSerializer


class MedicineCategoryViewSet(viewsets.ModelViewSet):
    """CRUD for medicine categories."""

    queryset = MedicineCategory.objects.all()
    serializer_class = MedicineCategorySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["is_active", "parent"]
    search_fields = ["name", "code"]


class MedicineViewSet(viewsets.ModelViewSet):
    """Full CRUD for medicines with search, filtering, and interaction checks."""

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        "category", "manufacturer", "dosage_form",
        "schedule_class", "requires_prescription", "is_active",
    ]
    search_fields = ["name", "generic_name", "brand_name", "ndc", "barcode"]
    ordering_fields = ["name", "unit_price", "created_at"]

    def get_queryset(self):
        return Medicine.objects.select_related("category", "manufacturer")

    def get_serializer_class(self):
        if self.action == "list":
            return MedicineListSerializer
        return MedicineSerializer

    @action(detail=False, methods=["get"])
    def search(self, request):
        """Quick search by name, generic name, NDC, or barcode."""
        query = request.query_params.get("q", "")
        if len(query) < 2:
            return Response([])
        medicines = Medicine.objects.filter(
            Q(name__icontains=query)
            | Q(generic_name__icontains=query)
            | Q(barcode__icontains=query)
            | Q(ndc__icontains=query),
            is_active=True,
        ).select_related("category", "manufacturer")[:20]
        serializer = MedicineListSerializer(medicines, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def interactions(self, request, pk=None):
        """List all known interactions for a single medicine."""
        medicine = self.get_object()
        interactions = DrugInteraction.objects.filter(
            Q(medicine_a=medicine) | Q(medicine_b=medicine),
            is_active=True,
        ).select_related("medicine_a", "medicine_b")
        serializer = DrugInteractionSerializer(interactions, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="check-interactions")
    def check_interactions(self, request):
        """Check interactions among a list of medicine IDs."""
        ser = InteractionCheckSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ids = ser.validated_data["medicine_ids"]
        interactions = DrugInteraction.check_interactions(ids)
        result = DrugInteractionSerializer(interactions, many=True).data
        return Response({
            "has_interactions": len(result) > 0,
            "count": len(result),
            "interactions": result,
        })


class DosageViewSet(viewsets.ModelViewSet):
    """CRUD for dosage information linked to medicines."""

    queryset = Dosage.objects.select_related("medicine").all()
    serializer_class = DosageSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["medicine", "age_group"]


class DrugInteractionViewSet(viewsets.ModelViewSet):
    """CRUD for drug interaction records."""

    queryset = DrugInteraction.objects.select_related(
        "medicine_a", "medicine_b"
    ).all()
    serializer_class = DrugInteractionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["severity", "is_active"]
    search_fields = ["medicine_a__name", "medicine_b__name", "description"]
