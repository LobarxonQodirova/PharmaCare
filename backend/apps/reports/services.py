"""Service layer for generating report data."""

import logging
from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum, Count, F, Q
from django.utils import timezone

logger = logging.getLogger(__name__)


def generate_sales_report(start_date, end_date, period="daily", user=None):
    """Build or refresh a SalesReport for the given window.

    Returns the SalesReport model instance.
    """
    from apps.sales.models import Sale, SaleItem
    from .models import SalesReport

    sales = Sale.objects.filter(
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
        status=Sale.Status.COMPLETED,
    )

    total_transactions = sales.count()
    total_revenue = sales.aggregate(s=Sum("total_amount"))["s"] or Decimal("0.00")

    items = SaleItem.objects.filter(sale__in=sales)
    total_items = items.aggregate(s=Sum("quantity"))["s"] or 0
    total_cost = items.aggregate(
        s=Sum(F("quantity") * F("medicine__unit_cost"))
    )["s"] or Decimal("0.00")

    top_items = (
        items.values("medicine__name")
        .annotate(qty=Sum("quantity"), rev=Sum("line_total"))
        .order_by("-qty")[:10]
    )
    top_selling = [
        {"name": i["medicine__name"], "quantity": i["qty"], "revenue": str(i["rev"])}
        for i in top_items
    ]

    payment_agg = (
        sales.values("payment_method")
        .annotate(total=Sum("total_amount"), count=Count("id"))
        .order_by("-total")
    )
    payment_breakdown = {
        p["payment_method"]: {"total": str(p["total"]), "count": p["count"]}
        for p in payment_agg
    }

    report, _ = SalesReport.objects.update_or_create(
        period=period,
        start_date=start_date,
        end_date=end_date,
        defaults={
            "total_transactions": total_transactions,
            "total_revenue": total_revenue,
            "total_cost": total_cost,
            "total_profit": total_revenue - total_cost,
            "total_items_sold": total_items,
            "top_selling_items": top_selling,
            "payment_breakdown": payment_breakdown,
            "generated_by": user,
        },
    )
    logger.info("Sales report generated for %s to %s", start_date, end_date)
    return report


def generate_inventory_report(user=None):
    """Build a point-in-time InventoryReport for today."""
    from apps.inventory.models import Medicine, Stock, Batch, ExpiryAlert
    from .models import InventoryReport

    today = timezone.now().date()
    expiry_window = today + timedelta(days=90)

    total_products = Medicine.objects.filter(is_active=True).count()
    stock_agg = Stock.objects.aggregate(
        total_units=Sum("quantity"),
        total_value=Sum(F("quantity") * F("medicine__unit_cost")),
    )

    low_stock = (
        Medicine.objects.filter(is_active=True)
        .annotate(current=Sum("stock_records__quantity"))
        .filter(
            Q(current__lte=F("reorder_level")) | Q(current__isnull=True)
        )
        .count()
    )
    out_of_stock = (
        Medicine.objects.filter(is_active=True)
        .annotate(current=Sum("stock_records__quantity"))
        .filter(Q(current=0) | Q(current__isnull=True))
        .count()
    )
    expiring_soon = Batch.objects.filter(
        status=Batch.Status.ACTIVE,
        expiry_date__lte=expiry_window,
        quantity_remaining__gt=0,
    ).count()
    expired = Batch.objects.filter(status=Batch.Status.EXPIRED).count()

    category_breakdown = dict(
        Medicine.objects.filter(is_active=True)
        .values_list("category__name")
        .annotate(cnt=Count("id"))
    )

    report, _ = InventoryReport.objects.update_or_create(
        report_date=today,
        defaults={
            "total_products": total_products,
            "total_stock_units": stock_agg["total_units"] or 0,
            "total_stock_value": stock_agg["total_value"] or Decimal("0.00"),
            "low_stock_count": low_stock,
            "out_of_stock_count": out_of_stock,
            "expiring_soon_count": expiring_soon,
            "expired_count": expired,
            "category_breakdown": category_breakdown,
            "generated_by": user,
        },
    )
    logger.info("Inventory report generated for %s", today)
    return report


def generate_expiry_report(window_days=90, user=None):
    """Build an ExpiryReport listing batches expiring within window_days."""
    from apps.inventory.models import Batch
    from .models import ExpiryReport

    today = timezone.now().date()
    cutoff = today + timedelta(days=window_days)

    batches = Batch.objects.filter(
        status=Batch.Status.ACTIVE,
        expiry_date__lte=cutoff,
        quantity_remaining__gt=0,
    ).select_related("medicine").order_by("expiry_date")

    items = []
    total_units = 0
    total_value = Decimal("0.00")
    for b in batches:
        value = b.quantity_remaining * b.cost_per_unit
        items.append({
            "medicine": b.medicine.name,
            "batch_number": b.batch_number,
            "expiry_date": str(b.expiry_date),
            "days_left": (b.expiry_date - today).days,
            "quantity": b.quantity_remaining,
            "value": str(value),
        })
        total_units += b.quantity_remaining
        total_value += value

    report = ExpiryReport.objects.create(
        report_date=today,
        window_days=window_days,
        total_batches_expiring=len(items),
        total_units_expiring=total_units,
        total_value_at_risk=total_value,
        items=items,
        generated_by=user,
    )
    logger.info(
        "Expiry report generated: %d batches within %d days",
        len(items),
        window_days,
    )
    return report
