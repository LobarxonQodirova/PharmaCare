"""Serializers for customers app."""

from rest_framework import serializers
from .models import Customer, CustomerPrescription, LoyaltyPoints


class LoyaltyPointsSerializer(serializers.ModelSerializer):
    """Serializer for customer loyalty points."""

    tier_display = serializers.CharField(
        source="get_tier_display", read_only=True
    )

    class Meta:
        model = LoyaltyPoints
        fields = [
            "id", "customer", "points_balance", "total_points_earned",
            "total_points_redeemed", "tier", "tier_display",
            "last_earned_at", "last_redeemed_at",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "points_balance", "total_points_earned",
            "total_points_redeemed", "tier",
            "last_earned_at", "last_redeemed_at",
            "created_at", "updated_at",
        ]


class CustomerPrescriptionSerializer(serializers.ModelSerializer):
    """Serializer for customer-prescription links."""

    prescription_number = serializers.CharField(
        source="prescription.prescription_number", read_only=True
    )
    prescription_status = serializers.CharField(
        source="prescription.get_status_display", read_only=True
    )

    class Meta:
        model = CustomerPrescription
        fields = [
            "id", "customer", "prescription", "prescription_number",
            "prescription_status", "is_primary", "notes", "linked_at",
        ]
        read_only_fields = ["id", "linked_at"]


class CustomerSerializer(serializers.ModelSerializer):
    """Full serializer for Customer model."""

    full_name = serializers.CharField(read_only=True)
    total_purchases = serializers.IntegerField(read_only=True)
    loyalty_balance = serializers.IntegerField(read_only=True)
    loyalty_points = LoyaltyPointsSerializer(many=True, read_only=True)
    customer_prescriptions = CustomerPrescriptionSerializer(
        many=True, read_only=True
    )

    class Meta:
        model = Customer
        fields = [
            "id", "first_name", "last_name", "full_name",
            "email", "phone", "date_of_birth", "gender",
            "address", "city", "state", "zip_code",
            "allergies", "insurance_provider", "insurance_id",
            "notes", "is_active", "total_purchases",
            "loyalty_balance", "loyalty_points",
            "customer_prescriptions",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class CustomerListSerializer(serializers.ModelSerializer):
    """Compact serializer for customer lists / dropdowns."""

    full_name = serializers.CharField(read_only=True)
    loyalty_balance = serializers.IntegerField(read_only=True)

    class Meta:
        model = Customer
        fields = [
            "id", "full_name", "phone", "email",
            "insurance_provider", "loyalty_balance", "is_active",
        ]


class EarnPointsSerializer(serializers.Serializer):
    """Input serializer for earning loyalty points."""

    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
    )


class RedeemPointsSerializer(serializers.Serializer):
    """Input serializer for redeeming loyalty points."""

    points = serializers.IntegerField(min_value=1)
