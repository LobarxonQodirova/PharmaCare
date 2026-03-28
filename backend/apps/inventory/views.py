"""Views for inventory management."""

from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, F, Q, Count
from django.utils import timezone

from .models import MedicineCategory, Supplier, Medicine, Batch, Stock, ExpiryAlert
from .serializers import (
    MedicineCategorySerializer,
    SupplierSerializer,
    SupplierListSerializer,
    MedicineSerializer,
    MedicineListSerializer,
    BatchSerializer,
    StockSerializer,
    ExpiryAlertSerializer,
)


class MedicineCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for medicine categories."""

    queryset = MedicineCategory.objects.annotate(
        medicine_count=Count("medicines")
    )
    serializer_class = MedicineCategorySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["is_active", "parent"]
    search_fields = ["name"]


class SupplierViewSet(viewsets.ModelViewSet):
    """ViewSet for suppliers."""

    queryset = Supplier.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["is_active", "city", "country"]
    search_fields = ["name", "contact_person", "email"]
    ordering_fields = ["name", "rating", "created_at"]

    def get_serializer_class(self):
        if self.action == "list" and self.request.query_params.get("compact"):
            return SupplierListSerializer
        return SupplierSerializer


class MedicineViewSet(viewsets.ModelViewSet):
    """ViewSet for medicines with full CRUD and search."""

    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = [
        "category", "dosage_form", "schedule_class",
        "requires_prescription", "is_active", "supplier",
    ]
    search_fields = ["name", "generic_name", "brand_name", "sku", "barcode"]
    ordering_fields = ["name", "unit_price", "created_at"]

    def get_queryset(self):
        qs = Medicine.objects.select_related("category", "supplier").annotate(
            total_stock_val=Sum("stock_records__quantity")
        )
        low_stock = self.request.query_params.get("low_stock")
        if low_stock == "true":
            qs = qs.filter(
                Q(total_stock_val__lte=F("reorder_level")) |
                Q(total_stock_val__isnull=True)
            )
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return MedicineListSerializer
        return MedicineSerializer

    @action(detail=False, methods=["get"])
    def search(self, request):
        """Quick search for POS and prescription entry."""
        query = request.query_params.get("q", "")
        if len(query) < 2:
            return Response([])
        medicines = Medicine.objects.filter(
            Q(name__icontains=query) |
            Q(generic_name__icontains=query) |
            Q(barcode__icontains=query) |
            Q(sku__icontains=query),
            is_active=True,
        ).select_related("category")[:20]
        serializer = MedicineListSerializer(medicines, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def stock_info(self, request, pk=None):
        """Get detailed stock information for a medicine."""
        medicine = self.get_object()
        stocks = Stock.objects.filter(
            medicine=medicine, batch__status="active", quantity__gt=0
        ).select_related("batch").order_by("batch__expiry_date")
        serializer = StockSerializer(stocks, many=True)
        return Response({
            "medicine": medicine.name,
            "total_stock": medicine.total_stock,
            "is_low_stock": medicine.is_low_stock,
            "reorder_level": medicine.reorder_level,
            "stock_by_batch": serializer.data,
        })

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        """Get all medicines with low stock."""
        medicines = Medicine.objects.filter(is_active=True).annotate(
            current_stock=Sum("stock_records__quantity")
        ).filter(
            Q(current_stock__lte=F("reorder_level")) |
            Q(current_stock__isnull=True)
        ).select_related("category")
        serializer = MedicineListSerializer(medicines, many=True)
        return Response(serializer.data)


class BatchViewSet(viewsets.ModelViewSet):
    """ViewSet for batch management."""

    queryset = Batch.objects.select_related("medicine", "supplier").all()
    serializer_class = BatchSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["medicine", "status", "supplier"]
    search_fields = ["batch_number", "medicine__name"]
    ordering_fields = ["expiry_date", "created_at"]

    def perform_create(self, serializer):
        batch = serializer.save(received_by=self.request.user)
        Stock.objects.create(
            medicine=batch.medicine,
            batch=batch,
            quantity=batch.quantity_received,
        )

    @action(detail=False, methods=["get"])
    def expiring_soon(self, request):
        """Get batches expiring within the configured alert period."""
        days = int(request.query_params.get("days", 90))
        cutoff = timezone.now().date() + timezone.timedelta(days=days)
        batches = self.get_queryset().filter(
            expiry_date__lte=cutoff,
            status=Batch.Status.ACTIVE,
            quantity_remaining__gt=0,
        )
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)


class StockViewSet(viewsets.ModelViewSet):
    """ViewSet for stock records."""

    queryset = Stock.objects.select_related("medicine", "batch").all()
    serializer_class = StockSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["medicine", "batch"]
    http_method_names = ["get", "post", "put", "patch", "head"]

    @action(detail=False, methods=["post"])
    def adjust(self, request):
        """Adjust stock quantity (for inventory counts)."""
        medicine_id = request.data.get("medicine")
        batch_id = request.data.get("batch")
        new_quantity = request.data.get("quantity")

        if new_quantity is None or int(new_quantity) < 0:
            return Response(
                {"error": "Valid quantity is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            stock = Stock.objects.get(medicine_id=medicine_id, batch_id=batch_id)
        except Stock.DoesNotExist:
            return Response(
                {"error": "Stock record not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        old_qty = stock.quantity
        stock.quantity = int(new_quantity)
        stock.last_counted = timezone.now()
        stock.counted_by = request.user
        stock.save()

        batch = stock.batch
        diff = int(new_quantity) - old_qty
        batch.quantity_remaining = max(0, batch.quantity_remaining + diff)
        batch.save(update_fields=["quantity_remaining"])

        return Response({
            "message": "Stock adjusted successfully.",
            "old_quantity": old_qty,
            "new_quantity": stock.quantity,
            "adjustment": diff,
        })


class ExpiryAlertViewSet(viewsets.ModelViewSet):
    """ViewSet for expiry alerts."""

    queryset = ExpiryAlert.objects.select_related(
        "medicine", "batch", "acknowledged_by"
    ).all()
    serializer_class = ExpiryAlertSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["severity", "is_acknowledged", "medicine"]
    ordering_fields = ["days_until_expiry", "created_at"]
    http_method_names = ["get", "patch", "head"]

    @action(detail=True, methods=["patch"])
    def acknowledge(self, request, pk=None):
        """Acknowledge an expiry alert."""
        alert = self.get_object()
        alert.is_acknowledged = True
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.notes = request.data.get("notes", "")
        alert.save()
        serializer = self.get_serializer(alert)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """Get summary counts by severity."""
        summary = (
            ExpiryAlert.objects
            .filter(is_acknowledged=False)
            .values("severity")
            .annotate(count=Count("id"))
            .order_by("severity")
        )
        return Response({
            "unacknowledged_total": ExpiryAlert.objects.filter(
                is_acknowledged=False
            ).count(),
            "by_severity": list(summary),
        })
