"""URL configuration for inventory app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    MedicineCategoryViewSet,
    SupplierViewSet,
    MedicineViewSet,
    BatchViewSet,
    StockViewSet,
    ExpiryAlertViewSet,
)

router = DefaultRouter()
router.register(r"categories", MedicineCategoryViewSet, basename="category")
router.register(r"suppliers", SupplierViewSet, basename="supplier")
router.register(r"medicines", MedicineViewSet, basename="medicine")
router.register(r"batches", BatchViewSet, basename="batch")
router.register(r"stock", StockViewSet, basename="stock")
router.register(r"expiry-alerts", ExpiryAlertViewSet, basename="expiry-alert")

urlpatterns = [
    path("", include(router.urls)),
]
