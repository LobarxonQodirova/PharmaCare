"""Admin configuration for customers app."""

from django.contrib import admin
from .models import Customer, CustomerPrescription, LoyaltyPoints


class CustomerPrescriptionInline(admin.TabularInline):
    model = CustomerPrescription
    extra = 0
    raw_id_fields = ["prescription"]


class LoyaltyPointsInline(admin.StackedInline):
    model = LoyaltyPoints
    extra = 0
    readonly_fields = [
        "total_points_earned", "total_points_redeemed",
        "last_earned_at", "last_redeemed_at",
    ]


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        "last_name", "first_name", "phone", "email",
        "insurance_provider", "is_active", "created_at",
    ]
    list_filter = ["is_active", "gender", "city"]
    search_fields = [
        "first_name", "last_name", "email", "phone", "insurance_id",
    ]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [LoyaltyPointsInline, CustomerPrescriptionInline]
    fieldsets = (
        ("Personal Information", {
            "fields": (
                "first_name", "last_name", "email", "phone",
                "date_of_birth", "gender",
            ),
        }),
        ("Address", {
            "fields": ("address", "city", "state", "zip_code"),
        }),
        ("Medical", {
            "fields": ("allergies", "insurance_provider", "insurance_id"),
        }),
        ("Status", {
            "fields": ("is_active", "notes", "created_at", "updated_at"),
        }),
    )


@admin.register(CustomerPrescription)
class CustomerPrescriptionAdmin(admin.ModelAdmin):
    list_display = ["customer", "prescription", "is_primary", "linked_at"]
    list_filter = ["is_primary"]
    search_fields = [
        "customer__first_name", "customer__last_name",
        "prescription__prescription_number",
    ]
    raw_id_fields = ["customer", "prescription"]


@admin.register(LoyaltyPoints)
class LoyaltyPointsAdmin(admin.ModelAdmin):
    list_display = [
        "customer", "points_balance", "total_points_earned",
        "tier", "last_earned_at",
    ]
    list_filter = ["tier"]
    search_fields = ["customer__first_name", "customer__last_name"]
    raw_id_fields = ["customer"]
    readonly_fields = [
        "total_points_earned", "total_points_redeemed",
        "last_earned_at", "last_redeemed_at",
        "created_at", "updated_at",
    ]
