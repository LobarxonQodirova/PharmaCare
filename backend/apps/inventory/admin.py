"""Admin configuration for inventory app."""

from django.contrib import admin
from .models import MedicineCategory, Supplier, Medicine, Batch, Stock, ExpiryAlert


@admin.register(MedicineCategory)
class MedicineCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "parent", "is_active", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name"]


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = [
        "name", "contact_person", "email", "phone",
        "city", "is_active", "rating",
    ]
    list_filter = ["is_active", "city", "country"]
    search_fields = ["name", "contact_person", "email"]


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = [
        "name", "generic_name", "sku", "category", "dosage_form",
        "strength", "unit_price", "schedule_class", "is_active",
    ]
    list_filter = [
        "category", "dosage_form", "schedule_class",
        "requires_prescription", "is_active",
    ]
    search_fields = ["name", "generic_name", "brand_name", "sku", "barcode"]
    raw_id_fields = ["supplier", "category"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = [
        "medicine", "batch_number", "manufacture_date",
        "expiry_date", "quantity_received", "quantity_remaining",
        "status",
    ]
    list_filter = ["status", "medicine__category"]
    search_fields = ["batch_number", "medicine__name"]
    raw_id_fields = ["medicine", "supplier", "received_by"]
    date_hierarchy = "expiry_date"


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = [
        "medicine", "batch", "quantity", "location",
        "last_counted", "updated_at",
    ]
    list_filter = ["medicine__category"]
    search_fields = ["medicine__name", "batch__batch_number"]
    raw_id_fields = ["medicine", "batch", "counted_by"]


@admin.register(ExpiryAlert)
class ExpiryAlertAdmin(admin.ModelAdmin):
    list_display = [
        "medicine", "batch", "severity", "days_until_expiry",
        "is_acknowledged", "created_at",
    ]
    list_filter = ["severity", "is_acknowledged"]
    search_fields = ["medicine__name", "batch__batch_number"]
    raw_id_fields = ["medicine", "batch", "acknowledged_by"]
    date_hierarchy = "created_at"
