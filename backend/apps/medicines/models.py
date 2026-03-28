"""Models for medicines catalogue, manufacturers, dosages, and drug interactions."""

from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Manufacturer(models.Model):
    """Pharmaceutical manufacturer / drug company."""

    name = models.CharField(max_length=200, unique=True)
    country = models.CharField(max_length=100, default="United States")
    website = models.URLField(blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    fda_registration = models.CharField(
        max_length=50,
        blank=True,
        help_text="FDA establishment registration number",
    )
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Manufacturer"
        verbose_name_plural = "Manufacturers"

    def __str__(self):
        return self.name


class MedicineCategory(models.Model):
    """Therapeutic / pharmacological category for medicines."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(
        max_length=20,
        unique=True,
        help_text="Short code, e.g. ANALG, ANTIBI",
    )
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
        return f"{self.code} - {self.name}"


class Medicine(models.Model):
    """Core medicine / drug product model.

    This is the canonical product master; inventory batches and stock
    records in the *inventory* app reference this model.
    """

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
    ndc = models.CharField(
        max_length=20,
        unique=True,
        help_text="National Drug Code",
    )
    barcode = models.CharField(max_length=50, blank=True, db_index=True)
    category = models.ForeignKey(
        MedicineCategory,
        on_delete=models.PROTECT,
        related_name="medicines",
    )
    manufacturer = models.ForeignKey(
        Manufacturer,
        on_delete=models.PROTECT,
        related_name="medicines",
    )
    dosage_form = models.CharField(
        max_length=20,
        choices=DosageForm.choices,
        default=DosageForm.TABLET,
    )
    strength = models.CharField(max_length=50, help_text="e.g., 500mg, 10ml")
    route_of_administration = models.CharField(
        max_length=50,
        default="Oral",
        help_text="e.g., Oral, Topical, IV",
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
        help_text="Minimum stock before reorder alert",
    )
    storage_conditions = models.CharField(max_length=200, blank=True)
    contraindications = models.TextField(blank=True)
    side_effects = models.TextField(blank=True)
    description = models.TextField(blank=True)
    requires_prescription = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(upload_to="medicines/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Medicine"
        verbose_name_plural = "Medicines"
        indexes = [
            models.Index(fields=["ndc"]),
            models.Index(fields=["generic_name"]),
            models.Index(fields=["barcode"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.strength}) - {self.get_dosage_form_display()}"

    @property
    def profit_margin(self):
        if self.unit_cost > 0:
            return ((self.unit_price - self.unit_cost) / self.unit_cost) * 100
        return Decimal("0.00")


class Dosage(models.Model):
    """Recommended dosage information for a medicine."""

    class AgeGroup(models.TextChoices):
        INFANT = "infant", "Infant (0-1 yr)"
        CHILD = "child", "Child (1-12 yr)"
        ADOLESCENT = "adolescent", "Adolescent (12-18 yr)"
        ADULT = "adult", "Adult (18-65 yr)"
        ELDERLY = "elderly", "Elderly (65+ yr)"

    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="dosages",
    )
    age_group = models.CharField(
        max_length=20,
        choices=AgeGroup.choices,
        default=AgeGroup.ADULT,
    )
    dosage_amount = models.CharField(
        max_length=100,
        help_text="e.g., 500mg, 10ml, 2 tablets",
    )
    frequency = models.CharField(
        max_length=100,
        help_text="e.g., Twice daily, Every 8 hours",
    )
    duration = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g., 7 days, Until symptoms resolve",
    )
    max_daily_dose = models.CharField(
        max_length=100,
        blank=True,
        help_text="Maximum allowed daily dose",
    )
    instructions = models.TextField(
        blank=True,
        help_text="Special instructions, e.g., Take with food",
    )
    warnings = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["medicine", "age_group"]
        verbose_name = "Dosage"
        verbose_name_plural = "Dosages"
        unique_together = ["medicine", "age_group"]

    def __str__(self):
        return (
            f"{self.medicine.name} - {self.get_age_group_display()}: "
            f"{self.dosage_amount} {self.frequency}"
        )


class DrugInteraction(models.Model):
    """Known interactions between two medicines."""

    class Severity(models.TextChoices):
        MINOR = "minor", "Minor"
        MODERATE = "moderate", "Moderate"
        MAJOR = "major", "Major"
        CONTRAINDICATED = "contraindicated", "Contraindicated"

    medicine_a = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="interactions_as_a",
    )
    medicine_b = models.ForeignKey(
        Medicine,
        on_delete=models.CASCADE,
        related_name="interactions_as_b",
    )
    severity = models.CharField(
        max_length=20,
        choices=Severity.choices,
    )
    description = models.TextField(
        help_text="Description of the interaction and its clinical significance",
    )
    effect = models.TextField(
        help_text="What happens when these drugs are combined",
    )
    recommendation = models.TextField(
        help_text="Recommended action (avoid, monitor, adjust dose, etc.)",
    )
    source = models.CharField(
        max_length=200,
        blank=True,
        help_text="Reference source, e.g. FDA, DrugBank",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-severity", "medicine_a__name"]
        verbose_name = "Drug Interaction"
        verbose_name_plural = "Drug Interactions"
        unique_together = ["medicine_a", "medicine_b"]

    def __str__(self):
        return (
            f"[{self.get_severity_display()}] "
            f"{self.medicine_a.name} + {self.medicine_b.name}"
        )

    def save(self, *args, **kwargs):
        """Ensure medicine_a always has the lower pk to avoid duplicates."""
        if self.medicine_a_id and self.medicine_b_id:
            if self.medicine_a_id > self.medicine_b_id:
                self.medicine_a, self.medicine_b = self.medicine_b, self.medicine_a
        super().save(*args, **kwargs)

    @classmethod
    def check_interactions(cls, medicine_ids):
        """Return all interactions among a list of medicine IDs."""
        return cls.objects.filter(
            is_active=True,
            medicine_a_id__in=medicine_ids,
            medicine_b_id__in=medicine_ids,
        ).select_related("medicine_a", "medicine_b")
