"""Admin configuration for medicines app."""

from django.contrib import admin
from .models import Manufacturer, MedicineCategory, Medicine, Dosage, DrugInteraction


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ["name", "country", "fda_registration", "is_active", "created_at"]
    list_filter = ["is_active", "country"]
    search_fields = ["name", "contact_email"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(MedicineCategory)
class MedicineCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "parent", "is_active", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "code"]


class DosageInline(admin.TabularInline):
    model = Dosage
    extra = 0
    fields = [
        "age_group", "dosage_amount", "frequency",
        "duration", "max_daily_dose", "instructions",
    ]


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = [
        "name", "generic_name", "ndc", "category",
        "manufacturer", "dosage_form", "strength",
        "unit_price", "schedule_class", "is_active",
    ]
    list_filter = [
        "category", "manufacturer", "dosage_form",
        "schedule_class", "requires_prescription", "is_active",
    ]
    search_fields = ["name", "generic_name", "brand_name", "ndc", "barcode"]
    raw_id_fields = ["category", "manufacturer"]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [DosageInline]
    fieldsets = (
        ("Basic Information", {
            "fields": (
                "name", "generic_name", "brand_name", "ndc", "barcode", "image",
            ),
        }),
        ("Classification", {
            "fields": (
                "category", "manufacturer", "dosage_form", "strength",
                "route_of_administration", "schedule_class",
            ),
        }),
        ("Pricing", {
            "fields": ("unit_cost", "unit_price", "reorder_level"),
        }),
        ("Clinical Information", {
            "fields": (
                "contraindications", "side_effects", "storage_conditions",
                "description", "requires_prescription",
            ),
        }),
        ("Status", {
            "fields": ("is_active", "created_at", "updated_at"),
        }),
    )


@admin.register(Dosage)
class DosageAdmin(admin.ModelAdmin):
    list_display = [
        "medicine", "age_group", "dosage_amount",
        "frequency", "max_daily_dose",
    ]
    list_filter = ["age_group"]
    search_fields = ["medicine__name"]
    raw_id_fields = ["medicine"]


@admin.register(DrugInteraction)
class DrugInteractionAdmin(admin.ModelAdmin):
    list_display = [
        "medicine_a", "medicine_b", "severity",
        "is_active", "created_at",
    ]
    list_filter = ["severity", "is_active"]
    search_fields = [
        "medicine_a__name", "medicine_b__name", "description",
    ]
    raw_id_fields = ["medicine_a", "medicine_b"]
    readonly_fields = ["created_at", "updated_at"]
