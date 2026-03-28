"""Models for persisted report snapshots."""

from django.db import models
from django.conf import settings


class SalesReport(models.Model):
    """Aggregated daily / weekly / monthly sales report snapshot."""

    class Period(models.TextChoices):
        DAILY = "daily", "Daily"
        WEEKLY = "weekly", "Weekly"
        MONTHLY = "monthly", "Monthly"

    period = models.CharField(max_length=10, choices=Period.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    total_transactions = models.PositiveIntegerField(default=0)
    total_revenue = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    total_cost = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    total_profit = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    total_items_sold = models.PositiveIntegerField(default=0)
    top_selling_items = models.JSONField(
        default=list,
        help_text="List of top-selling medicines with quantities",
    )
    payment_breakdown = models.JSONField(
        default=dict,
        help_text="Revenue by payment method",
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "Sales Report"
        verbose_name_plural = "Sales Reports"
        unique_together = ["period", "start_date", "end_date"]

    def __str__(self):
        return (
            f"{self.get_period_display()} Sales Report "
            f"({self.start_date} - {self.end_date})"
        )


class InventoryReport(models.Model):
    """Point-in-time snapshot of inventory levels."""

    report_date = models.DateField(unique=True)
    total_products = models.PositiveIntegerField(default=0)
    total_stock_units = models.PositiveIntegerField(default=0)
    total_stock_value = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    low_stock_count = models.PositiveIntegerField(default=0)
    out_of_stock_count = models.PositiveIntegerField(default=0)
    expiring_soon_count = models.PositiveIntegerField(default=0)
    expired_count = models.PositiveIntegerField(default=0)
    category_breakdown = models.JSONField(
        default=dict,
        help_text="Stock counts grouped by medicine category",
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-report_date"]
        verbose_name = "Inventory Report"
        verbose_name_plural = "Inventory Reports"

    def __str__(self):
        return f"Inventory Report - {self.report_date}"


class ExpiryReport(models.Model):
    """Snapshot of medicines expiring within a given window."""

    report_date = models.DateField()
    window_days = models.PositiveIntegerField(
        default=90,
        help_text="Number of days in the look-ahead window",
    )
    total_batches_expiring = models.PositiveIntegerField(default=0)
    total_units_expiring = models.PositiveIntegerField(default=0)
    total_value_at_risk = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    items = models.JSONField(
        default=list,
        help_text="Detailed list of expiring batches",
    )
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-report_date"]
        verbose_name = "Expiry Report"
        verbose_name_plural = "Expiry Reports"

    def __str__(self):
        return (
            f"Expiry Report - {self.report_date} "
            f"(next {self.window_days} days)"
        )
