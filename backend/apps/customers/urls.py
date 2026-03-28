"""URL configuration for customers app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CustomerViewSet,
    CustomerPrescriptionViewSet,
    LoyaltyPointsViewSet,
)

router = DefaultRouter()
router.register(r"customers", CustomerViewSet, basename="customer")
router.register(
    r"customer-prescriptions",
    CustomerPrescriptionViewSet,
    basename="customer-prescription",
)
router.register(r"loyalty", LoyaltyPointsViewSet, basename="loyalty")

urlpatterns = [
    path("", include(router.urls)),
]
