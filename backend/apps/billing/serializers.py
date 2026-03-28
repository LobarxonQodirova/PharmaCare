"""Serializers for billing app."""

from rest_framework import serializers
from .models import Invoice, Payment, InsuranceClaim


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payments."""

    method_display = serializers.CharField(
        source="get_method_display", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    received_by_name = serializers.CharField(
        source="received_by.get_full_name", read_only=True, default=None
    )

    class Meta:
        model = Payment
        fields = [
            "id", "payment_reference", "invoice", "amount",
            "method", "method_display", "status", "status_display",
            "transaction_id", "received_by", "received_by_name",
            "notes", "paid_at",
        ]
        read_only_fields = ["id", "payment_reference", "paid_at"]


class InsuranceClaimSerializer(serializers.ModelSerializer):
    """Serializer for insurance claims."""

    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )

    class Meta:
        model = InsuranceClaim
        fields = [
            "id", "claim_number", "invoice",
            "insurance_provider", "policy_number", "group_number",
            "subscriber_name", "subscriber_id", "patient_relationship",
            "diagnosis_codes", "procedure_codes",
            "amount_claimed", "amount_approved",
            "copay", "deductible",
            "status", "status_display", "denial_reason",
            "submitted_at", "processed_at", "submitted_by",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "claim_number", "submitted_at",
            "processed_at", "created_at", "updated_at",
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    """Full serializer for invoices with nested payments and claims."""

    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    customer_name = serializers.CharField(
        source="customer.full_name", read_only=True, default=None
    )
    payments = PaymentSerializer(many=True, read_only=True)
    insurance_claims = InsuranceClaimSerializer(many=True, read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id", "invoice_number", "sale", "customer", "customer_name",
            "subtotal", "tax_amount", "discount_amount",
            "insurance_covered", "patient_responsibility",
            "total_amount", "amount_paid", "balance_due",
            "due_date", "status", "status_display",
            "notes", "created_by",
            "payments", "insurance_claims",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "invoice_number", "balance_due",
            "created_at", "updated_at",
        ]


class InvoiceListSerializer(serializers.ModelSerializer):
    """Compact serializer for invoice lists."""

    customer_name = serializers.CharField(
        source="customer.full_name", read_only=True, default=None
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )

    class Meta:
        model = Invoice
        fields = [
            "id", "invoice_number", "customer_name",
            "total_amount", "amount_paid", "balance_due",
            "status", "status_display", "due_date", "created_at",
        ]
