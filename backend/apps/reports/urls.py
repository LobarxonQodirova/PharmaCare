"""URL configuration for reports app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    SalesReportViewSet,
    InventoryReportViewSet,
    ExpiryReportViewSet,
)

router = DefaultRouter()
router.register(r"sales", SalesReportViewSet, basename="sales-report")
router.register(r"inventory", InventoryReportViewSet, basename="inventory-report")
router.register(r"expiry", ExpiryReportViewSet, basename="expiry-report")

urlpatterns = [
    path("", include(router.urls)),
]
