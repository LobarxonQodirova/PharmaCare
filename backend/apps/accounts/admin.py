"""Admin configuration for accounts app."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, Pharmacist, Technician


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        "email", "first_name", "last_name", "role",
        "is_active", "is_staff", "created_at",
    ]
    list_filter = ["role", "is_active", "is_staff"]
    search_fields = ["email", "first_name", "last_name"]
    ordering = ["-created_at"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal Info", {
            "fields": ("first_name", "last_name", "phone", "date_of_birth", "address")
        }),
        ("Role & Permissions", {
            "fields": ("role", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")
        }),
        ("Dates", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "email", "first_name", "last_name", "role",
                "password1", "password2",
            ),
        }),
    )


@admin.register(Pharmacist)
class PharmacistAdmin(admin.ModelAdmin):
    list_display = [
        "user", "license_number", "license_expiry",
        "is_license_active", "can_verify_prescriptions",
    ]
    list_filter = ["is_license_active", "can_verify_prescriptions"]
    search_fields = ["user__email", "user__first_name", "user__last_name", "license_number"]
    raw_id_fields = ["user"]


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = [
        "user", "certification_number", "supervised_by",
        "can_dispense", "training_completed",
    ]
    list_filter = ["can_dispense", "training_completed"]
    search_fields = [
        "user__email", "user__first_name", "user__last_name",
        "certification_number",
    ]
    raw_id_fields = ["user", "supervised_by"]
