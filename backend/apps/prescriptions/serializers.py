"""Serializers for prescriptions app."""

from rest_framework import serializers
from django.utils import timezone

from .models import PatientRecord, Prescription, PrescriptionItem, Dispensation


class PatientRecordSerializer(serializers.ModelSerializer):
    """Full serializer for patient records."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = PatientRecord
        fields = [
            "id", "first_name", "last_name", "full_name",
            "date_of_birth", "gender", "phone", "email",
            "address", "allergies", "medical_conditions",
            "insurance_provider", "insurance_id",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PatientRecordListSerializer(serializers.ModelSerializer):
    """Compact patient serializer for dropdowns."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = PatientRecord
        fields = ["id", "full_name", "date_of_birth", "phone", "insurance_id"]


class DispensationSerializer(serializers.ModelSerializer):
    """Serializer for dispensation records."""

    medicine_name = serializers.CharField(
        source="prescription_item.medicine.name", read_only=True
    )
    batch_number = serializers.CharField(
        source="batch.batch_number", read_only=True
    )
    dispensed_by_name = serializers.CharField(
        source="dispensed_by.get_full_name", read_only=True, default=None
    )

    class Meta:
        model = Dispensation
        fields = [
            "id", "prescription_item", "medicine_name",
            "batch", "batch_number", "quantity",
            "dispensed_by", "dispensed_by_name",
            "verified_by", "counseling_provided",
            "counseling_notes", "patient_signature",
            "notes", "dispensed_at",
        ]
        read_only_fields = ["id", "dispensed_at"]

    def validate(self, data):
        item = data.get("prescription_item")
        qty = data.get("quantity", 0)
        if item and qty > item.remaining_to_dispense:
            raise serializers.ValidationError(
                {"quantity": "Cannot dispense more than the remaining prescribed quantity."}
            )
        batch = data.get("batch")
        if batch and qty > batch.quantity_remaining:
            raise serializers.ValidationError(
                {"quantity": "Insufficient stock in the selected batch."}
            )
        if batch and batch.is_expired:
            raise serializers.ValidationError(
                {"batch": "Cannot dispense from an expired batch."}
            )
        return data


class PrescriptionItemSerializer(serializers.ModelSerializer):
    """Serializer for prescription line items."""

    medicine_name = serializers.CharField(
        source="medicine.name", read_only=True
    )
    remaining_to_dispense = serializers.IntegerField(read_only=True)
    dispensations = DispensationSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionItem
        fields = [
            "id", "prescription", "medicine", "medicine_name",
            "dosage", "quantity_prescribed", "quantity_dispensed",
            "remaining_to_dispense", "refills_allowed", "refills_used",
            "instructions", "substitution_allowed", "is_dispensed",
            "dispensations", "created_at",
        ]
        read_only_fields = ["id", "quantity_dispensed", "is_dispensed", "created_at"]


class PrescriptionSerializer(serializers.ModelSerializer):
    """Full prescription serializer with nested items."""

    patient_name = serializers.CharField(
        source="patient.full_name", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    items = PrescriptionItemSerializer(many=True, read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    verified_by_name = serializers.CharField(
        source="verified_by.get_full_name", read_only=True, default=None
    )

    class Meta:
        model = Prescription
        fields = [
            "id", "prescription_number", "patient", "patient_name",
            "prescriber_name", "prescriber_license", "prescriber_phone",
            "prescriber_address", "date_prescribed", "date_received",
            "valid_until", "status", "status_display",
            "verified_by", "verified_by_name", "verified_at",
            "diagnosis", "notes", "image", "is_expired",
            "items", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "date_received", "verified_at",
            "created_by", "created_at", "updated_at",
        ]


class PrescriptionListSerializer(serializers.ModelSerializer):
    """Compact serializer for prescription lists."""

    patient_name = serializers.CharField(
        source="patient.full_name", read_only=True
    )
    status_display = serializers.CharField(
        source="get_status_display", read_only=True
    )
    item_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Prescription
        fields = [
            "id", "prescription_number", "patient_name",
            "prescriber_name", "date_prescribed", "valid_until",
            "status", "status_display", "item_count",
            "date_received", "created_at",
        ]


class PrescriptionVerifySerializer(serializers.Serializer):
    """Serializer for verifying a prescription."""

    notes = serializers.CharField(required=False, allow_blank=True, default="")
