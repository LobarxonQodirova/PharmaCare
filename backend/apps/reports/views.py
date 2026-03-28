"""Views for reports app."""

from datetime import datetime, timedelta

from rest_framework import viewsets, permissions, status as http_status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import serializers as drf_serializers
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from apps.accounts.permissions import IsPharmacistOrAdmin

from .models import SalesReport, InventoryReport, ExpiryReport
from . import services


class SalesReportSerializer(drf_serializers.ModelSerializer):
    period_display = drf_serializers.CharField(
        source="get_period_display", read_only=True
    )

    class Meta:
        model = SalesReport
        fields = "__all__"
        read_only_fields = ["id", "created_at"]


class InventoryReportSerializer(drf_serializers.ModelSerializer):
    class Meta:
        model = InventoryReport
        fields = "__all__"
        read_only_fields = ["id", "created_at"]


class ExpiryReportSerializer(drf_serializers.ModelSerializer):
    class Meta:
        model = ExpiryReport
        fields = "__all__"
        read_only_fields = ["id", "created_at"]


class SalesReportViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only access to persisted sales reports + on-demand generation."""

    queryset = SalesReport.objects.all()
    serializer_class = SalesReportSerializer
    permission_classes = [IsPharmacistOrAdmin]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["period"]

    @action(detail=False, methods=["post"])
    def generate(self, request):
        """Generate (or refresh) a sales report for a date range."""
        start = request.data.get("start_date")
        end = request.data.get("end_date")
        period = request.data.get("period", "daily")

        if not start or not end:
            return Response(
                {"error": "start_date and end_date are required."},
                status=http_status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = datetime.strptime(start, "%Y-%m-%d").date()
            end_date = datetime.strptime(end, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"error": "Dates must be in YYYY-MM-DD format."},
                status=http_status.HTTP_400_BAD_REQUEST,
            )

        report = services.generate_sales_report(
            start_date, end_date, period=period, user=request.user
        )
        return Response(SalesReportSerializer(report).data)

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        """Quick dashboard metrics for today / this week / this month."""
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        month_start = today.replace(day=1)

        from apps.sales.models import Sale
        from django.db.models import Sum, Count

        def _metrics(qs):
            agg = qs.aggregate(
                revenue=Sum("total_amount"),
                count=Count("id"),
            )
            return {
                "revenue": str(agg["revenue"] or 0),
                "transactions": agg["count"],
            }

        base = Sale.objects.filter(status=Sale.Status.COMPLETED)

        return Response({
            "today": _metrics(base.filter(created_at__date=today)),
            "this_week": _metrics(base.filter(created_at__date__gte=week_start)),
            "this_month": _metrics(base.filter(created_at__date__gte=month_start)),
        })


class InventoryReportViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only access to inventory reports + on-demand generation."""

    queryset = InventoryReport.objects.all()
    serializer_class = InventoryReportSerializer
    permission_classes = [IsPharmacistOrAdmin]

    @action(detail=False, methods=["post"])
    def generate(self, request):
        """Generate (or refresh) today's inventory report."""
        report = services.generate_inventory_report(user=request.user)
        return Response(InventoryReportSerializer(report).data)


class ExpiryReportViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only access to expiry reports + on-demand generation."""

    queryset = ExpiryReport.objects.all()
    serializer_class = ExpiryReportSerializer
    permission_classes = [IsPharmacistOrAdmin]

    @action(detail=False, methods=["post"])
    def generate(self, request):
        """Generate an expiry report with configurable window."""
        window = int(request.data.get("window_days", 90))
        report = services.generate_expiry_report(
            window_days=window, user=request.user
        )
        return Response(ExpiryReportSerializer(report).data)
