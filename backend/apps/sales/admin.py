"""Admin configuration for sales app."""

from django.contrib import admin
from .models import Sale, SaleItem, Receipt, Return


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    raw_id_fields = ["medicine", "batch"]
    readonly_fields = ["line_total"]


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = [
        "invoice_number", "customer", "cashier",
        "total_amount", "payment_method", "status", "created_at",
    ]
    list_filter = ["status", "payment_method"]
    search_fields = ["invoice_number"]
    raw_id_fields = ["customer", "cashier", "prescription"]
    readonly_fields = ["invoice_number", "created_at", "updated_at"]
    date_hierarchy = "created_at"
    inlines = [SaleItemInline]


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = [
        "sale", "medicine", "batch", "quantity",
        "unit_price", "discount_percent", "line_total",
    ]
    search_fields = ["sale__invoice_number", "medicine__name"]
    raw_id_fields = ["sale", "medicine", "batch"]
    readonly_fields = ["line_total"]


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = [
        "receipt_number", "sale", "customer_name",
        "total_amount", "payment_method", "created_at",
    ]
    search_fields = ["receipt_number", "customer_name"]
    readonly_fields = ["receipt_number", "created_at"]


@admin.register(Return)
class ReturnAdmin(admin.ModelAdmin):
    list_display = [
        "return_number", "sale", "sale_item",
        "quantity", "reason", "status",
        "refund_amount", "restock", "created_at",
    ]
    list_filter = ["status", "reason", "restock"]
    search_fields = ["return_number", "sale__invoice_number"]
    raw_id_fields = ["sale", "sale_item", "processed_by"]
    readonly_fields = ["return_number", "created_at", "updated_at"]
