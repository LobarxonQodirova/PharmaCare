"""Views for billing, payments, and insurance claims."""

from rest_framework import viewsets, permissions, status as http_status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from apps.accounts.permissions import IsPharmacistOrAdmin

from .models import Invoice, Payment, InsuranceClaim
from .serializers import (
    InvoiceSerializer,
    InvoiceListSerializer,
    PaymentSerializer,
    InsuranceClaimSerializer,
)
from . import services


class InvoiceViewSet(viewsets.ModelViewSet):
    """CRUD for invoices."""

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "customer"]
    search_fields = ["invoice_number"]
    ordering_fields = ["total_amount", "created_at", "due_date"]

    def get_queryset(self):
        return (
            Invoice.objects
            .select_related("customer", "sale", "created_by")
            .prefetch_related("payments", "insurance_claims")
        )

    def get_serializer_class(self):
        if self.action == "list":
            return InvoiceListSerializer
        return InvoiceSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def send(self, request, pk=None):
        """Mark an invoice as sent."""
        invoice = self.get_object()
        if invoice.status != Invoice.Status.DRAFT:
            return Response(
                {"error": "Only draft invoices can be sent."},
                status=http_status.HTTP_400_BAD_REQUEST,
            )
        invoice.status = Invoice.Status.SENT
        invoice.save(update_fields=["status", "updated_at"])
        return Response(InvoiceSerializer(invoice).data)

    @action(detail=True, methods=["post"], url_path="generate-from-sale")
    def generate_from_sale(self, request, pk=None):
        """Auto-generate an invoice from the sale attached to this record."""
        invoice = self.get_object()
        services.populate_invoice_from_sale(invoice)
        return Response(InvoiceSerializer(invoice).data)


class PaymentViewSet(viewsets.ModelViewSet):
    """CRUD for payments against invoices."""

    queryset = Payment.objects.select_related("invoice", "received_by").all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["invoice", "method", "status"]
    ordering_fields = ["paid_at", "amount"]

    def perform_create(self, serializer):
        serializer.save(
            received_by=self.request.user,
            status=Payment.Status.COMPLETED,
        )

    @action(detail=True, methods=["post"])
    def refund(self, request, pk=None):
        """Refund a completed payment."""
        payment = self.get_object()
        if payment.status != Payment.Status.COMPLETED:
            return Response(
                {"error": "Only completed payments can be refunded."},
                status=http_status.HTTP_400_BAD_REQUEST,
            )
        payment.status = Payment.Status.REFUNDED
        payment.save()
        return Response(PaymentSerializer(payment).data)


class InsuranceClaimViewSet(viewsets.ModelViewSet):
    """CRUD for insurance claims."""

    queryset = InsuranceClaim.objects.select_related(
        "invoice", "submitted_by"
    ).all()
    serializer_class = InsuranceClaimSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "insurance_provider"]
    search_fields = ["claim_number", "subscriber_name", "policy_number"]
    ordering_fields = ["created_at", "amount_claimed"]

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        """Submit a draft claim to the insurance provider."""
        claim = self.get_object()
        if claim.status != InsuranceClaim.Status.DRAFT:
            return Response(
                {"error": "Only draft claims can be submitted."},
                status=http_status.HTTP_400_BAD_REQUEST,
            )
        claim.status = InsuranceClaim.Status.SUBMITTED
        claim.submitted_at = timezone.now()
        claim.submitted_by = request.user
        claim.save()
        return Response(InsuranceClaimSerializer(claim).data)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsPharmacistOrAdmin],
    )
    def process(self, request, pk=None):
        """Process an insurance claim (approve, partially approve, or deny)."""
        claim = self.get_object()
        decision = request.data.get("decision")  # approved, partial, denied
        amount_approved = request.data.get("amount_approved", 0)
        denial_reason = request.data.get("denial_reason", "")

        if decision == "approved":
            claim.status = InsuranceClaim.Status.APPROVED
            claim.amount_approved = claim.amount_claimed
        elif decision == "partial":
            claim.status = InsuranceClaim.Status.PARTIALLY_APPROVED
            from decimal import Decimal
            claim.amount_approved = Decimal(str(amount_approved))
        elif decision == "denied":
            claim.status = InsuranceClaim.Status.DENIED
            claim.denial_reason = denial_reason
        else:
            return Response(
                {"error": "decision must be 'approved', 'partial', or 'denied'."},
                status=http_status.HTTP_400_BAD_REQUEST,
            )

        claim.processed_at = timezone.now()
        claim.save()

        if claim.amount_approved > 0:
            invoice = claim.invoice
            invoice.insurance_covered = claim.amount_approved
            invoice.patient_responsibility = (
                invoice.total_amount - claim.amount_approved
            )
            invoice.save()

        return Response(InsuranceClaimSerializer(claim).data)
