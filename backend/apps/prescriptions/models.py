"""Models for prescription management and dispensation tracking."""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal


class PatientRecord(models.Model):
    """Minimal patient demographic record linked to prescriptions."""

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(
        max_length=10,
        choices=[("M", "Male"), ("F", "Female"), ("O", "Other")],
    )
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    allergies = models.TextField(
        blank=True,
        help_text="Known drug allergies, comma-separated",
    )
    medical_conditions = models.TextField(blank=True)
    insurance_provider = models.CharField(max_length=200, blank=True)
    insurance_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "Patient Record"
        verbose_name_plural = "Patient Records"

    def __str__(self):
        return f"{self.last_name}, {self.first_name} (DOB: {self.date_of_birth})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Prescription(models.Model):
    """A prescription issued by a physician for a patient."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending Verification"
        VERIFIED = "verified", "Verified"
        PARTIALLY_DISPENSED = "partial", "Partially Dispensed"
        DISPENSED = "dispensed", "Fully Dispensed"
        CANCELLED = "cancelled", "Cancelled"
        EXPIRED = "expired", "Expired"

    prescription_number = models.CharField(max_length=30, unique=True)
    patient = models.ForeignKey(
        PatientRecord,
        on_delete=models.CASCADE,
        related_name="prescriptions",
    )
    prescriber_name = models.CharField(max_length=200)
    prescriber_license = models.CharField(max_length=50)
    prescriber_phone = models.CharField(max_length=20, blank=True)
    prescriber_address = models.TextField(blank=True)
    date_prescribed = models.DateField()
    date_received = models.DateTimeField(auto_now_add=True)
    valid_until = models.DateField(
        help_text="Prescription expiry / valid-until date",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_prescriptions",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    diagnosis = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="prescriptions/",
        blank=True,
        null=True,
        help_text="Scanned copy of the original prescription",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_prescriptions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_received"]
        verbose_name = "Prescription"
        verbose_name_plural = "Prescriptions"
        indexes = [
            models.Index(fields=["prescription_number"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"Rx#{self.prescription_number} - {self.patient.full_name}"

    @property
    def is_expired(self):
        from django.utils import timezone
        return self.valid_until < timezone.now().date()


class PrescriptionItem(models.Model):
    """A single medicine line-item on a prescription."""

    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="items",
    )
    medicine = models.ForeignKey(
        "inventory.Medicine",
        on_delete=models.PROTECT,
        related_name="prescription_items",
    )
    dosage = models.CharField(max_length=100, help_text="e.g., 500mg twice daily")
    quantity_prescribed = models.PositiveIntegerField()
    quantity_dispensed = models.PositiveIntegerField(default=0)
    refills_allowed = models.PositiveIntegerField(default=0)
    refills_used = models.PositiveIntegerField(default=0)
    instructions = models.TextField(blank=True)
    substitution_allowed = models.BooleanField(
        default=True,
        help_text="Whether generic substitution is permitted",
    )
    is_dispensed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["prescription", "id"]
        verbose_name = "Prescription Item"
        verbose_name_plural = "Prescription Items"

    def __str__(self):
        return (
            f"{self.medicine.name} x{self.quantity_prescribed} "
            f"(Rx#{self.prescription.prescription_number})"
        )

    @property
    def remaining_to_dispense(self):
        return self.quantity_prescribed - self.quantity_dispensed


class Dispensation(models.Model):
    """Record of actually dispensing medicine against a prescription item."""

    prescription_item = models.ForeignKey(
        PrescriptionItem,
        on_delete=models.CASCADE,
        related_name="dispensations",
    )
    batch = models.ForeignKey(
        "inventory.Batch",
        on_delete=models.PROTECT,
        related_name="dispensations",
    )
    quantity = models.PositiveIntegerField()
    dispensed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="dispensations",
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_dispensations",
        help_text="Pharmacist who verified the dispensation",
    )
    counseling_provided = models.BooleanField(default=False)
    counseling_notes = models.TextField(blank=True)
    patient_signature = models.BooleanField(
        default=False,
        help_text="Patient acknowledged receipt",
    )
    notes = models.TextField(blank=True)
    dispensed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-dispensed_at"]
        verbose_name = "Dispensation"
        verbose_name_plural = "Dispensations"

    def __str__(self):
        return (
            f"Dispensed {self.quantity}x {self.prescription_item.medicine.name} "
            f"from batch {self.batch.batch_number}"
        )

    def save(self, *args, **kwargs):
        """Update prescription item dispensed quantity and batch stock."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            item = self.prescription_item
            item.quantity_dispensed += self.quantity
            if item.quantity_dispensed >= item.quantity_prescribed:
                item.is_dispensed = True
            item.save(update_fields=["quantity_dispensed", "is_dispensed"])

            batch = self.batch
            batch.quantity_remaining = max(
                0, batch.quantity_remaining - self.quantity
            )
            batch.save(update_fields=["quantity_remaining"])

            from apps.inventory.models import Stock
            stock = Stock.objects.filter(
                medicine=item.medicine, batch=batch
            ).first()
            if stock:
                stock.quantity = max(0, stock.quantity - self.quantity)
                stock.save(update_fields=["quantity"])
