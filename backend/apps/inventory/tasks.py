"""Celery tasks for inventory management."""

import logging
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.utils import timezone
from django.db.models import Sum, F, Q

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def check_expiring_medicines(self):
    """Scan batches and create / update ExpiryAlert records.

    Runs daily via Celery Beat (configured in config/celery.py).
    """
    from .models import Batch, ExpiryAlert, Medicine

    today = timezone.now().date()
    alert_days = getattr(settings, "EXPIRY_ALERT_DAYS", 90)
    cutoff = today + timedelta(days=alert_days)

    batches = Batch.objects.filter(
        status=Batch.Status.ACTIVE,
        quantity_remaining__gt=0,
        expiry_date__lte=cutoff,
    ).select_related("medicine")

    created_count = 0
    updated_count = 0

    for batch in batches:
        days_left = (batch.expiry_date - today).days

        if days_left < 0:
            severity = ExpiryAlert.Severity.EXPIRED
            batch.status = Batch.Status.EXPIRED
            batch.save(update_fields=["status"])
        elif days_left <= 7:
            severity = ExpiryAlert.Severity.CRITICAL
        elif days_left <= 30:
            severity = ExpiryAlert.Severity.HIGH
        elif days_left <= 90:
            severity = ExpiryAlert.Severity.MEDIUM
        else:
            severity = ExpiryAlert.Severity.LOW

        alert, created = ExpiryAlert.objects.update_or_create(
            batch=batch,
            medicine=batch.medicine,
            defaults={
                "severity": severity,
                "days_until_expiry": days_left,
            },
        )
        if created:
            created_count += 1
        else:
            updated_count += 1

    logger.info(
        "Expiry check complete: %d alerts created, %d updated",
        created_count,
        updated_count,
    )
    return {"created": created_count, "updated": updated_count}


@shared_task(bind=True, max_retries=3)
def check_low_stock(self):
    """Identify medicines whose total stock is at or below the reorder level."""
    from .models import Medicine, Stock

    low_stock_medicines = (
        Medicine.objects.filter(is_active=True)
        .annotate(current_stock=Sum("stock_records__quantity"))
        .filter(
            Q(current_stock__lte=F("reorder_level"))
            | Q(current_stock__isnull=True)
        )
    )

    results = []
    for med in low_stock_medicines:
        current = med.current_stock or 0
        results.append({
            "medicine_id": med.id,
            "name": med.name,
            "current_stock": current,
            "reorder_level": med.reorder_level,
        })

    logger.info("Low-stock check complete: %d items below threshold", len(results))
    return {"low_stock_count": len(results), "items": results}


@shared_task(bind=True, max_retries=3)
def generate_daily_sales_summary(self):
    """Aggregate today's sales figures for the daily summary report."""
    from apps.sales.models import Sale

    today = timezone.now().date()
    sales_qs = Sale.objects.filter(
        created_at__date=today,
        status=Sale.Status.COMPLETED,
    )
    total_revenue = sales_qs.aggregate(total=Sum("total_amount"))["total"] or 0
    total_transactions = sales_qs.count()

    logger.info(
        "Daily summary for %s: %d transactions, $%s revenue",
        today,
        total_transactions,
        total_revenue,
    )
    return {
        "date": str(today),
        "transactions": total_transactions,
        "revenue": str(total_revenue),
    }


@shared_task
def generate_purchase_order_pdf(purchase_order_id):
    """Generate a PDF for a purchase order (placeholder for wkhtmltopdf / weasyprint)."""
    from .models import PurchaseOrder

    try:
        po = PurchaseOrder.objects.select_related("supplier").get(id=purchase_order_id)
    except PurchaseOrder.DoesNotExist:
        logger.error("PurchaseOrder %s not found", purchase_order_id)
        return None

    logger.info("PDF generation requested for PO #%s", po.po_number)
    return {"po_id": po.id, "po_number": po.po_number, "status": "generated"}
