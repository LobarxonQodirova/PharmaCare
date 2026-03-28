"""Serializers for medicines app."""

from rest_framework import serializers
from .models import Manufacturer, MedicineCategory, Medicine, Dosage, DrugInteraction


class ManufacturerSerializer(serializers.ModelSerializer):
    """Full serializer for Manufacturer model."""

    medicine_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Manufacturer
        fields = [
            "id", "name", "country", "website", "contact_email",
            "contact_phone", "fda_registration", "is_active",
            "medicine_count", "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ManufacturerListSerializer(serializers.ModelSerializer):
    """Compact serializer for dropdowns."""

    class Meta:
        model = Manufacturer
        fields = ["id", "name", "country"]


class MedicineCategorySerializer(serializers.ModelSerializer):
    """Serializer for MedicineCategory with nested subcategories."""

    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = MedicineCategory
        fields = [
            "id", "name", "code", "description", "parent",
            "is_active", "subcategories", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_subcategories(self, obj):
        children = obj.subcategories.filter(is_active=True)
        return MedicineCategorySerializer(children, many=True).data


class DosageSerializer(serializers.ModelSerializer):
    """Serializer for Dosage model."""

    age_group_display = serializers.CharField(
        source="get_age_group_display", read_only=True
    )

    class Meta:
        model = Dosage
        fields = [
            "id", "medicine", "age_group", "age_group_display",
            "dosage_amount", "frequency", "duration",
            "max_daily_dose", "instructions", "warnings",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class DrugInteractionSerializer(serializers.ModelSerializer):
    """Serializer for DrugInteraction model."""

    medicine_a_name = serializers.CharField(
        source="medicine_a.name", read_only=True
    )
    medicine_b_name = serializers.CharField(
        source="medicine_b.name", read_only=True
    )
    severity_display = serializers.CharField(
        source="get_severity_display", read_only=True
    )

    class Meta:
        model = DrugInteraction
        fields = [
            "id", "medicine_a", "medicine_a_name",
            "medicine_b", "medicine_b_name",
            "severity", "severity_display",
            "description", "effect", "recommendation",
            "source", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MedicineSerializer(serializers.ModelSerializer):
    """Full serializer for Medicine model."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    manufacturer_name = serializers.CharField(
        source="manufacturer.name", read_only=True
    )
    dosage_form_display = serializers.CharField(
        source="get_dosage_form_display", read_only=True
    )
    schedule_display = serializers.CharField(
        source="get_schedule_class_display", read_only=True
    )
    profit_margin = serializers.DecimalField(
        max_digits=6, decimal_places=2, read_only=True
    )
    dosages = DosageSerializer(many=True, read_only=True)
    interaction_count = serializers.SerializerMethodField()

    class Meta:
        model = Medicine
        fields = [
            "id", "name", "generic_name", "brand_name", "ndc", "barcode",
            "category", "category_name", "manufacturer", "manufacturer_name",
            "dosage_form", "dosage_form_display", "strength",
            "route_of_administration", "schedule_class", "schedule_display",
            "unit_cost", "unit_price", "profit_margin", "reorder_level",
            "storage_conditions", "contraindications", "side_effects",
            "description", "requires_prescription", "is_active",
            "image", "dosages", "interaction_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_interaction_count(self, obj):
        return (
            obj.interactions_as_a.filter(is_active=True).count()
            + obj.interactions_as_b.filter(is_active=True).count()
        )


class MedicineListSerializer(serializers.ModelSerializer):
    """Compact serializer for search results and lists."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    manufacturer_name = serializers.CharField(
        source="manufacturer.name", read_only=True
    )

    class Meta:
        model = Medicine
        fields = [
            "id", "name", "generic_name", "ndc", "barcode",
            "category_name", "manufacturer_name", "dosage_form",
            "strength", "unit_price", "requires_prescription", "is_active",
        ]


class InteractionCheckSerializer(serializers.Serializer):
    """Serializer for checking interactions among a set of medicine IDs."""

    medicine_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=2,
        max_length=20,
        help_text="List of medicine IDs to check for interactions",
    )
