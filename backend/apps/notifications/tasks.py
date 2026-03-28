"""Celery tasks for sending notifications."""

import logging
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task
def send_expiry_notifications():
    """Create in-app notifications for all unacknowledged expiry alerts.

    Designed to run after the check_expiring_medicines task.
    """
    from apps.inventory.models import ExpiryAlert
    from . import services

    alerts = ExpiryAlert.objects.filter(
        is_acknowledged=False,
    ).select_related("medicine", "batch")

    count = 0
    for alert in alerts:
        services.notify_expiry_alert(
            medicine_name=alert.medicine.name,
            batch_number=alert.batch.batch_number,
            days_left=alert.days_until_expiry,
            severity=alert.get_severity_display(),
        )
        count += 1

    logger.info("Expiry notifications sent for %d alerts", count)
    return {"notifications_sent": count}


@shared_task
def send_low_stock_notifications():
    """Create in-app notifications for all low-stock medicines.

    Designed to run after the check_low_stock task.
    """
    from django.db.models import Sum, F, Q
    from apps.inventory.models import Medicine
    from . import services

    low_stock = (
        Medicine.objects.filter(is_active=True)
        .annotate(current_stock=Sum("stock_records__quantity"))
        .filter(
            Q(current_stock__lte=F("reorder_level"))
            | Q(current_stock__isnull=True)
        )
    )

    count = 0
    for med in low_stock:
        services.notify_low_stock(
            medicine_name=med.name,
            current_stock=med.current_stock or 0,
            reorder_level=med.reorder_level,
        )
        count += 1

    logger.info("Low-stock notifications sent for %d medicines", count)
    return {"notifications_sent": count}


@shared_task
def send_email_notification_task(recipient_email, subject, body, html_body=None):
    """Async wrapper around the email-sending service."""
    from . import services

    success = services.send_email_notification(
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        html_body=html_body,
    )
    return {"email": recipient_email, "sent": success}


@shared_task
def send_prescription_ready_notification(prescription_id):
    """Notify the customer that their prescription is ready for pickup."""
    from apps.prescriptions.models import Prescription
    from apps.customers.models import Customer
    from . import services

    try:
        rx = Prescription.objects.select_related("patient").get(id=prescription_id)
    except Prescription.DoesNotExist:
        logger.error("Prescription %s not found", prescription_id)
        return None

    patient = rx.patient
    if patient.email:
        services.send_email_notification(
            recipient_email=patient.email,
            subject=f"Your prescription Rx#{rx.prescription_number} is ready",
            body=(
                f"Dear {patient.full_name},\n\n"
                f"Your prescription Rx#{rx.prescription_number} is ready "
                f"for pickup at the pharmacy.\n\n"
                f"Thank you,\nPharmaCare"
            ),
        )

    return {"prescription_id": prescription_id, "patient": patient.full_name}
