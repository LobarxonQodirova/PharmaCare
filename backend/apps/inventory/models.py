"""Models for inventory management."""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal


class MedicineCategory(models.Model):
    """Category for organizing medicines."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subcategories",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Medicine Category"
        verbose_name_plural = "Medicine Categories"

    def __str__(self):
        return self.name


class Supplier(models.Model):
    """Supplier of medicines and pharmacy products."""

    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="United States")
    tax_id = models.CharField(max_length=50, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    payment_terms = models.CharField(max_length=50, default="Net 30")
    is_active = models.BooleanField(default=True)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"

    def __str__(self):
        return self.name


class Medicine(models.Model):
    """Core medicine/drug product model."""

    class DosageForm(models.TextChoices):
        TABLET = "tablet", "Tablet"
        CAPSULE = "capsule", "Capsule"
        SYRUP = "syrup", "Syrup"
        INJECTION = "injection", "Injection"
        CREAM = "cream", "Cream"
        OINTMENT = "ointment", "Ointment"
        DROPS = "drops", "Drops"
        INHALER = "inhaler", "Inhaler"
        SUSPENSION = "suspension", "Suspension"
        POWDER = "powder", "Powder"
        GEL = "gel", "Gel"
        PATCH = "patch", "Patch"
        SUPPOSITORY = "suppository", "Suppository"
        SOLUTION = "solution", "Solution"
        SPRAY = "spray", "Spray"
        OTHER = "other", "Other"

    class ScheduleClass(models.TextChoices):
        OTC = "OTC", "Over the Counter"
        RX = "Rx", "Prescription Only"
        C2 = "C-II", "Schedule II"
        C3 = "C-III", "Schedule III"
        C4 = "C-IV", "Schedule IV"
        C5 = "C-V", "Schedule V"

    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200)
    brand_name = models.CharField(max_length=200, blank=True)
    sku = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=50, blank=True, db_index=True)
    category = models.ForeignKey(
        MedicineCategory,
        on_delete=models.PROTECT,
        related_name="medicines",
    )
    dosage_form = models.CharField(
        max_length=20,
        choices=DosageForm.choices,
        default=DosageForm.TABLET,
    )
    strength = models.CharField(max_length=50, help_text="e.g., 500mg, 10ml")
    manufacturer = models.CharField(max_length=200)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="medicines",
    )
    schedule_class = models.CharField(
        max_length=10,
        choices=ScheduleClass.choices,
        default=ScheduleClass.OTC,
    )
    unit_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    reorder_level = models.PositiveIntegerField(
        default=10,
        help_text="Minimum stock level before reorder alert",
    )
    storage_conditions = models.CharField(max_length=200, blank=True)
    contraindications = models.TextField(
        blank=True,
        help_text="Known contraindications, one per line",
    )
    side_effects = models.TextField(blank=True)
    description = models.TextField(blank=True)
    requires_prescription = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Medicine"
        verbose_name_plural = "Medicines"
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["generic_name"]),
            models.Index(fields=["barcode"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.strength}) - {self.get_dosage_form_display()}"

    @property
    def total_stock(self):
        return self.stock_records.aggregate(
            total=models.Sum("quantity")
        )["total"] or 0

    @property
    def is_low_stock(self):
        return self.total_stock <= self.reorder_level

    @property
    def profit_margin(self):
        if self.unit_cost > 0:
            return ((self.unit_price - self.unit_cost) / self.unit_cost) * 100
        return Decimal("0.00")


class Batch(models.Model):
    """Batch tracking for medicines."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        RECALLED = "recalled", "Recalled"
        QUARANTINE = "quarantine", "Quarantine"

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="batches",
    )
    batch_number = models.CharField(max_length=50)
    manufacture_date = models.DateField()
    expiry_date = models.DateField(db_index=True)
    quantity_received = models.PositiveIntegerField()
    quantity_remaining = models.PositiveIntegerField()
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="batches",
    )
    cost_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="received_batches",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["expiry_date"]
        verbose_name = "Batch"
        verbose_name_plural = "Batches"
        unique_together = ["medicine", "batch_number"]
        indexes = [
            models.Index(fields=["expiry_date", "status"]),
        ]

    def __str__(self):
        return f"{self.medicine.name} - Batch #{self.batch_number}"

    @property
    def is_expired(self):
        from django.utils import timezone
        return self.expiry_date < timezone.now().date()

    @property
    def days_until_expiry(self):
        from django.utils import timezone
        delta = self.expiry_date - timezone.now().date()
        return delta.days


class Stock(models.Model):
    """Current stock levels for medicines."""

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="stock_records",
    )
    batch = models.ForeignKey(
        Batch,
        on_delete=models.CASCADE,
        related_name="stock_records",
    )
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
    )
    location = models.CharField(
        max_length=100,
        blank=True,
        help_text="Shelf/storage location in the pharmacy",
    )
    last_counted = models.DateTimeField(null=True, blank=True)
    counted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stock_counts",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Stock Record"
        verbose_name_plural = "Stock Records"
        unique_together = ["medicine", "batch"]

    def __str__(self):
        return f"{self.medicine.name} - Batch {self.batch.batch_number}: {self.quantity} units"


class ExpiryAlert(models.Model):
    """Alerts for medicines approaching expiry."""

    class Severity(models.TextChoices):
        LOW = "low", "Low (90+ days)"
        MEDIUM = "medium", "Medium (30-90 days)"
        HIGH = "high", "High (7-30 days)"
        CRITICAL = "critical", "Critical (<7 days)"
        EXPIRED = "expired", "Expired"

    batch = models.ForeignKey(
        Batch,
        on_delete=models.CASCADE,
        related_name="expiry_alerts",
    )
    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="expiry_alerts",
    )
    severity = models.CharField(
        max_length=20,
        choices=Severity.choices,
    )
    days_until_expiry = models.IntegerField()
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="acknowledged_alerts",
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["days_until_expiry"]
        verbose_name = "Expiry Alert"
        verbose_name_plural = "Expiry Alerts"

    def __str__(self):
        return (
            f"[{self.get_severity_display()}] {self.medicine.name} - "
            f"Batch {self.batch.batch_number} expires in {self.days_until_expiry} days"
        )
