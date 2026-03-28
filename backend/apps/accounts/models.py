"""User, Pharmacist, and Technician models for PharmaCare."""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.core.validators import RegexValidator


phone_validator = RegexValidator(
    regex=r"^\+?1?\d{9,15}$",
    message="Phone number must be in the format: '+999999999'. Up to 15 digits allowed.",
)


class UserManager(BaseUserManager):
    """Custom user manager supporting email-based authentication."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom User model with role-based access control."""

    class Role(models.TextChoices):
        ADMIN = "admin", "Administrator"
        PHARMACIST = "pharmacist", "Pharmacist"
        TECHNICIAN = "technician", "Pharmacy Technician"
        CASHIER = "cashier", "Cashier"

    username = None
    email = models.EmailField("email address", unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.TECHNICIAN,
    )
    phone = models.CharField(
        max_length=17,
        validators=[phone_validator],
        blank=True,
    )
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    @property
    def is_pharmacist(self):
        return self.role == self.Role.PHARMACIST

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN

    @property
    def is_technician(self):
        return self.role == self.Role.TECHNICIAN

    @property
    def is_cashier(self):
        return self.role == self.Role.CASHIER


class Pharmacist(models.Model):
    """Extended profile for pharmacists with license information."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="pharmacist_profile",
        limit_choices_to={"role": User.Role.PHARMACIST},
    )
    license_number = models.CharField(max_length=50, unique=True)
    license_expiry = models.DateField()
    specialization = models.CharField(max_length=100, blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    can_verify_prescriptions = models.BooleanField(default=True)
    is_license_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__last_name"]
        verbose_name = "Pharmacist"
        verbose_name_plural = "Pharmacists"

    def __str__(self):
        return f"RPh. {self.user.get_full_name()} (Lic: {self.license_number})"


class Technician(models.Model):
    """Extended profile for pharmacy technicians."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="technician_profile",
        limit_choices_to={"role": User.Role.TECHNICIAN},
    )
    certification_number = models.CharField(max_length=50, blank=True)
    certification_expiry = models.DateField(null=True, blank=True)
    supervised_by = models.ForeignKey(
        Pharmacist,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="supervised_technicians",
    )
    can_dispense = models.BooleanField(default=False)
    training_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__last_name"]
        verbose_name = "Technician"
        verbose_name_plural = "Technicians"

    def __str__(self):
        return f"Tech. {self.user.get_full_name()}"
