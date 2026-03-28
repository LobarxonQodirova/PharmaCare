"""Views for customer management and loyalty programme."""

from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Customer, CustomerPrescription, LoyaltyPoints
from .serializers import (
    CustomerSerializer,
    CustomerListSerializer,
    CustomerPrescriptionSerializer,
    LoyaltyPointsSerializer,
    EarnPointsSerializer,
    RedeemPointsSerializer,
)


class CustomerViewSet(viewsets.ModelViewSet):
    """CRUD for customers with loyalty point actions."""

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["is_active", "gender", "city"]
    search_fields = [
        "first_name", "last_name", "email", "phone", "insurance_id",
    ]
    ordering_fields = ["last_name", "created_at"]

    def get_queryset(self):
        return Customer.objects.prefetch_related(
            "loyalty_points", "customer_prescriptions__prescription"
        )

    def get_serializer_class(self):
        if self.action == "list" and self.request.query_params.get("compact"):
            return CustomerListSerializer
        return CustomerSerializer

    @action(detail=True, methods=["get"])
    def purchase_history(self, request, pk=None):
        """Return the customer's sale history."""
        customer = self.get_object()
        from apps.sales.serializers import SaleListSerializer
        from apps.sales.models import Sale

        sales = Sale.objects.filter(
            customer=customer, status=Sale.Status.COMPLETED
        ).order_by("-created_at")[:50]
        serializer = SaleListSerializer(sales, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="earn-points")
    def earn_points(self, request, pk=None):
        """Award loyalty points based on purchase amount."""
        customer = self.get_object()
        ser = EarnPointsSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        loyalty, _ = LoyaltyPoints.objects.get_or_create(customer=customer)
        earned = loyalty.earn_points(ser.validated_data["amount"])

        return Response({
            "points_earned": earned,
            "new_balance": loyalty.points_balance,
            "tier": loyalty.get_tier_display(),
        })

    @action(detail=True, methods=["post"], url_path="redeem-points")
    def redeem_points(self, request, pk=None):
        """Redeem loyalty points for a discount."""
        customer = self.get_object()
        ser = RedeemPointsSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        try:
            loyalty = LoyaltyPoints.objects.get(customer=customer)
        except LoyaltyPoints.DoesNotExist:
            return Response(
                {"error": "No loyalty account found for this customer."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            discount = loyalty.redeem_points(ser.validated_data["points"])
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            "points_redeemed": ser.validated_data["points"],
            "discount_amount": str(discount),
            "remaining_balance": loyalty.points_balance,
            "tier": loyalty.get_tier_display(),
        })


class CustomerPrescriptionViewSet(viewsets.ModelViewSet):
    """Manage links between customers and prescriptions."""

    queryset = CustomerPrescription.objects.select_related(
        "customer", "prescription"
    ).all()
    serializer_class = CustomerPrescriptionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["customer", "prescription", "is_primary"]


class LoyaltyPointsViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only access to loyalty point records."""

    queryset = LoyaltyPoints.objects.select_related("customer").all()
    serializer_class = LoyaltyPointsSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["customer", "tier"]
    ordering_fields = ["points_balance", "total_points_earned"]
