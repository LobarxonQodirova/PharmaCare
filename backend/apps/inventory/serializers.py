"""Serializers for inventory app."""

from rest_framework import serializers
from .models import MedicineCategory, Supplier, Medicine, Batch, Stock, ExpiryAlert


class MedicineCategorySerializer(serializers.ModelSerializer):
    """Serializer for MedicineCategory model."""

    subcategories = serializers.SerializerMethodField()
    medicine_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = MedicineCategory
        fields = [
            "id", "name", "description", "parent", "is_active",
            "subcategories", "medicine_count", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_subcategories(self, obj):
        children = obj.subcategories.filter(is_active=True)
        return MedicineCategorySerializer(children, many=True).data


class SupplierSerializer(serializers.ModelSerializer):
    """Serializer for Supplier model."""

    class Meta:
        model = Supplier
        fields = [
            "id", "name", "contact_person", "email", "phone",
            "address", "city", "state", "country", "tax_id",
            "license_number", "payment_terms", "is_active",
            "rating", "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SupplierListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for supplier dropdowns."""

    class Meta:
        model = Supplier
        fields = ["id", "name", "contact_person", "phone"]


class MedicineSerializer(serializers.ModelSerializer):
    """Full serializer for Medicine model."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    supplier_name = serializers.CharField(
        source="supplier.name", read_only=True, default=None
    )
    total_stock = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    dosage_form_display = serializers.CharField(
        source="get_dosage_form_display", read_only=True
    )
    schedule_display = serializers.CharField(
        source="get_schedule_class_display", read_only=True
    )

    class Meta:
        model = Medicine
        fields = [
            "id", "name", "generic_name", "brand_name", "sku", "barcode",
            "category", "category_name", "dosage_form", "dosage_form_display",
            "strength", "manufacturer", "supplier", "supplier_name",
            "schedule_class", "schedule_display", "unit_cost", "unit_price",
            "reorder_level", "storage_conditions", "contraindications",
            "side_effects", "description", "requires_prescription",
            "is_active", "total_stock", "is_low_stock",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MedicineListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for medicine lists and search."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    total_stock = serializers.IntegerField(read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Medicine
        fields = [
            "id", "name", "generic_name", "sku", "barcode",
            "category_name", "dosage_form", "strength",
            "unit_price", "total_stock", "is_low_stock",
            "requires_prescription", "is_active",
        ]


class BatchSerializer(serializers.ModelSerializer):
    """Serializer for Batch model."""

    medicine_name = serializers.CharField(source="medicine.name", read_only=True)
    supplier_name = serializers.CharField(
        source="supplier.name", read_only=True, default=None
    )
    is_expired = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )

    class Meta:
        model = Batch
        fields = [
            "id", "medicine", "medicine_name", "batch_number",
            "manufacture_date", "expiry_date", "quantity_received",
            "quantity_remaining", "supplier", "supplier_name",
            "cost_per_unit", "status", "status_display",
            "is_expired", "days_until_expiry", "received_by",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, data):
        if data.get("expiry_date") and data.get("manufacture_date"):
            if data["expiry_date"] <= data["manufacture_date"]:
                raise serializers.ValidationError(
                    {"expiry_date": "Expiry date must be after manufacture date."}
                )
        return data


class StockSerializer(serializers.ModelSerializer):
    """Serializer for Stock model."""

    medicine_name = serializers.CharField(source="medicine.name", read_only=True)
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)
    batch_expiry = serializers.DateField(source="batch.expiry_date", read_only=True)

    class Meta:
        model = Stock
        fields = [
            "id", "medicine", "medicine_name", "batch", "batch_number",
            "batch_expiry", "quantity", "location", "last_counted",
            "counted_by", "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]


class ExpiryAlertSerializer(serializers.ModelSerializer):
    """Serializer for ExpiryAlert model."""

    medicine_name = serializers.CharField(source="medicine.name", read_only=True)
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)
    expiry_date = serializers.DateField(source="batch.expiry_date", read_only=True)
    severity_display = serializers.CharField(
        source="get_severity_display", read_only=True
    )

    class Meta:
        model = ExpiryAlert
        fields = [
            "id", "batch", "batch_number", "medicine", "medicine_name",
            "expiry_date", "severity", "severity_display",
            "days_until_expiry", "is_acknowledged", "acknowledged_by",
            "acknowledged_at", "notes", "created_at",
        ]
        read_only_fields = ["id", "created_at"]
