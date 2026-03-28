"""Service layer for creating and sending notifications."""

import logging
from django.conf import settings
from django.core.mail import send_mail

from apps.accounts.models import User
from .models import Notification

logger = logging.getLogger(__name__)


def create_notification(
    recipient,
    title,
    message,
    level=Notification.Level.INFO,
    category=Notification.Category.SYSTEM,
    action_url="",
    metadata=None,
):
    """Create an in-app notification for a single user."""
    notification = Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        level=level,
        category=category,
        action_url=action_url,
        metadata=metadata or {},
    )
    logger.info("Notification created: [%s] %s -> %s", level, title, recipient)
    return notification


def notify_role(
    role,
    title,
    message,
    level=Notification.Level.INFO,
    category=Notification.Category.SYSTEM,
    action_url="",
    metadata=None,
):
    """Create notifications for all active users with the given role."""
    users = User.objects.filter(role=role, is_active=True)
    notifications = []
    for user in users:
        notifications.append(
            Notification(
                recipient=user,
                title=title,
                message=message,
                level=level,
                category=category,
                action_url=action_url,
                metadata=metadata or {},
            )
        )
    created = Notification.objects.bulk_create(notifications)
    logger.info(
        "Bulk notification created for role '%s': %d recipients",
        role,
        len(created),
    )
    return created


def send_email_notification(
    recipient_email,
    subject,
    body,
    html_body=None,
):
    """Send an email notification (uses Django's email backend)."""
    from_email = getattr(
        settings, "DEFAULT_FROM_EMAIL", "pharmacare@localhost"
    )
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=from_email,
            recipient_list=[recipient_email],
            html_message=html_body,
            fail_silently=False,
        )
        logger.info("Email sent to %s: %s", recipient_email, subject)
        return True
    except Exception:
        logger.exception("Failed to send email to %s", recipient_email)
        return False


def notify_low_stock(medicine_name, current_stock, reorder_level):
    """Notify pharmacists and admins about a low-stock medicine."""
    title = f"Low Stock Alert: {medicine_name}"
    message = (
        f"{medicine_name} has only {current_stock} units remaining "
        f"(reorder level: {reorder_level})."
    )
    notify_role(
        role=User.Role.PHARMACIST,
        title=title,
        message=message,
        level=Notification.Level.WARNING,
        category=Notification.Category.LOW_STOCK,
        action_url="/inventory?low_stock=true",
        metadata={
            "medicine_name": medicine_name,
            "current_stock": current_stock,
            "reorder_level": reorder_level,
        },
    )
    notify_role(
        role=User.Role.ADMIN,
        title=title,
        message=message,
        level=Notification.Level.WARNING,
        category=Notification.Category.LOW_STOCK,
        action_url="/inventory?low_stock=true",
    )


def notify_expiry_alert(medicine_name, batch_number, days_left, severity):
    """Notify pharmacists about an expiring batch."""
    title = f"Expiry Alert: {medicine_name} (Batch {batch_number})"
    message = (
        f"Batch {batch_number} of {medicine_name} will expire in "
        f"{days_left} day(s). Severity: {severity}."
    )
    notify_role(
        role=User.Role.PHARMACIST,
        title=title,
        message=message,
        level=Notification.Level.WARNING if days_left > 7 else Notification.Level.ERROR,
        category=Notification.Category.EXPIRY,
        action_url="/inventory/expiry-alerts",
        metadata={
            "medicine_name": medicine_name,
            "batch_number": batch_number,
            "days_left": days_left,
        },
    )
