"""Models for customer management, prescriptions, and loyalty programme."""

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from decimal import Decimal


phone_validator = RegexValidator(
    regex=r"^\+?1?\d{9,15}$",
    message="Phone number must be in the format: '+999999999'. Up to 15 digits.",
)


class Customer(models.Model):
    """Customer / patient that purchases from the pharmacy."""

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=17, validators=[phone_validator])
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=[("M", "Male"), ("F", "Female"), ("O", "Other")],
        blank=True,
    )
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    allergies = models.TextField(blank=True, help_text="Known drug allergies")
    insurance_provider = models.CharField(max_length=200, blank=True)
    insurance_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    def __str__(self):
        return f"{self.last_name}, {self.first_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def total_purchases(self):
        return self.sales.filter(status="completed").count()

    @property
    def loyalty_balance(self):
        pts = self.loyalty_points.first()
        return pts.points_balance if pts else 0


class CustomerPrescription(models.Model):
    """Tracks prescriptions linked to a customer for quick reference."""

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="customer_prescriptions",
    )
    prescription = models.ForeignKey(
        "prescriptions.Prescription",
        on_delete=models.CASCADE,
        related_name="customer_links",
    )
    is_primary = models.BooleanField(
        default=False,
        help_text="Primary / most recent prescription for this customer",
    )
    notes = models.TextField(blank=True)
    linked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-linked_at"]
        verbose_name = "Customer Prescription"
        verbose_name_plural = "Customer Prescriptions"
        unique_together = ["customer", "prescription"]

    def __str__(self):
        return (
            f"{self.customer.full_name} - "
            f"Rx#{self.prescription.prescription_number}"
        )


class LoyaltyPoints(models.Model):
    """Loyalty / rewards balance for a customer."""

    class Tier(models.TextChoices):
        BRONZE = "bronze", "Bronze"
        SILVER = "silver", "Silver"
        GOLD = "gold", "Gold"
        PLATINUM = "platinum", "Platinum"

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="loyalty_points",
    )
    points_balance = models.IntegerField(default=0)
    total_points_earned = models.IntegerField(default=0)
    total_points_redeemed = models.IntegerField(default=0)
    tier = models.CharField(
        max_length=20,
        choices=Tier.choices,
        default=Tier.BRONZE,
    )
    last_earned_at = models.DateTimeField(null=True, blank=True)
    last_redeemed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-points_balance"]
        verbose_name = "Loyalty Points"
        verbose_name_plural = "Loyalty Points"

    def __str__(self):
        return (
            f"{self.customer.full_name} - "
            f"{self.points_balance} pts ({self.get_tier_display()})"
        )

    def earn_points(self, amount):
        """Award points based on purchase amount ($1 = 1 point)."""
        from django.utils import timezone
        points = int(amount)
        self.points_balance += points
        self.total_points_earned += points
        self.last_earned_at = timezone.now()
        self._update_tier()
        self.save()
        return points

    def redeem_points(self, points):
        """Redeem points (100 pts = $1 discount)."""
        from django.utils import timezone
        if points > self.points_balance:
            raise ValueError("Insufficient points balance.")
        self.points_balance -= points
        self.total_points_redeemed += points
        self.last_redeemed_at = timezone.now()
        self._update_tier()
        self.save()
        return Decimal(str(points)) / Decimal("100")

    def _update_tier(self):
        """Recalculate tier based on total points earned."""
        earned = self.total_points_earned
        if earned >= 10000:
            self.tier = self.Tier.PLATINUM
        elif earned >= 5000:
            self.tier = self.Tier.GOLD
        elif earned >= 1000:
            self.tier = self.Tier.SILVER
        else:
            self.tier = self.Tier.BRONZE
