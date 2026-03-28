"""Models for invoicing, payments, and insurance claims."""

import uuid
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal


class Invoice(models.Model):
    """Invoice for a sale, potentially involving insurance."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SENT = "sent", "Sent"
        PAID = "paid", "Paid"
        PARTIALLY_PAID = "partial", "Partially Paid"
        OVERDUE = "overdue", "Overdue"
        CANCELLED = "cancelled", "Cancelled"

    invoice_number = models.CharField(max_length=30, unique=True, editable=False)
    sale = models.OneToOneField(
        "sales.Sale",
        on_delete=models.CASCADE,
        related_name="invoice",
    )
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoices",
    )
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    insurance_covered = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Amount covered by insurance",
    )
    patient_responsibility = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        help_text="Amount the patient must pay",
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance_due = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_invoices",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Invoice"
        verbose_name_plural = "Invoices"

    def __str__(self):
        return f"Invoice #{self.invoice_number} - ${self.total_amount}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{uuid.uuid4().hex[:10].upper()}"
        self.balance_due = self.total_amount - self.amount_paid - self.insurance_covered
        super().save(*args, **kwargs)


class Payment(models.Model):
    """A payment made against an invoice."""

    class Method(models.TextChoices):
        CASH = "cash", "Cash"
        CARD = "card", "Credit / Debit Card"
        INSURANCE = "insurance", "Insurance Payment"
        BANK_TRANSFER = "bank", "Bank Transfer"
        MOBILE = "mobile", "Mobile Payment"
        CHECK = "check", "Check"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    payment_reference = models.CharField(
        max_length=50, unique=True, editable=False
    )
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="payments",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    method = models.CharField(
        max_length=20,
        choices=Method.choices,
        default=Method.CASH,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="External transaction ID from payment gateway",
    )
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="received_payments",
    )
    notes = models.TextField(blank=True)
    paid_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-paid_at"]
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"Payment {self.payment_reference} - ${self.amount}"

    def save(self, *args, **kwargs):
        if not self.payment_reference:
            self.payment_reference = f"PAY-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)

        if self.status == self.Status.COMPLETED:
            invoice = self.invoice
            total_paid = invoice.payments.filter(
                status=self.Status.COMPLETED
            ).aggregate(s=models.Sum("amount"))["s"] or Decimal("0.00")
            invoice.amount_paid = total_paid
            if total_paid >= invoice.patient_responsibility:
                invoice.status = Invoice.Status.PAID
            elif total_paid > 0:
                invoice.status = Invoice.Status.PARTIALLY_PAID
            invoice.save()


class InsuranceClaim(models.Model):
    """Insurance claim submitted for a prescription / invoice."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        PROCESSING = "processing", "Processing"
        APPROVED = "approved", "Approved"
        PARTIALLY_APPROVED = "partial", "Partially Approved"
        DENIED = "denied", "Denied"
        APPEALED = "appealed", "Appealed"
        PAID = "paid", "Paid"

    claim_number = models.CharField(max_length=50, unique=True, editable=False)
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="insurance_claims",
    )
    insurance_provider = models.CharField(max_length=200)
    policy_number = models.CharField(max_length=50)
    group_number = models.CharField(max_length=50, blank=True)
    subscriber_name = models.CharField(max_length=200)
    subscriber_id = models.CharField(max_length=50)
    patient_relationship = models.CharField(
        max_length=20,
        default="self",
        help_text="Relationship to subscriber: self, spouse, child, other",
    )
    diagnosis_codes = models.JSONField(
        default=list,
        help_text="ICD-10 diagnosis codes",
    )
    procedure_codes = models.JSONField(
        default=list,
        help_text="CPT / HCPCS procedure codes",
    )
    amount_claimed = models.DecimalField(max_digits=12, decimal_places=2)
    amount_approved = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    copay = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    deductible = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    denial_reason = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="submitted_claims",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Insurance Claim"
        verbose_name_plural = "Insurance Claims"

    def __str__(self):
        return (
            f"Claim #{self.claim_number} - {self.insurance_provider} "
            f"(${self.amount_claimed})"
        )

    def save(self, *args, **kwargs):
        if not self.claim_number:
            self.claim_number = f"CLM-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)
