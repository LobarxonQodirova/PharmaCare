"""URL configuration for medicines app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ManufacturerViewSet,
    MedicineCategoryViewSet,
    MedicineViewSet,
    DosageViewSet,
    DrugInteractionViewSet,
)

router = DefaultRouter()
router.register(r"manufacturers", ManufacturerViewSet, basename="manufacturer")
router.register(r"categories", MedicineCategoryViewSet, basename="medicine-category")
router.register(r"medicines", MedicineViewSet, basename="medicine")
router.register(r"dosages", DosageViewSet, basename="dosage")
router.register(r"interactions", DrugInteractionViewSet, basename="drug-interaction")

urlpatterns = [
    path("", include(router.urls)),
]
