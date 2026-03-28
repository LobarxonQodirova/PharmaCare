"""URL configuration for prescriptions app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PatientRecordViewSet,
    PrescriptionViewSet,
    PrescriptionItemViewSet,
    DispensationViewSet,
)

router = DefaultRouter()
router.register(r"patients", PatientRecordViewSet, basename="patient")
router.register(r"prescriptions", PrescriptionViewSet, basename="prescription")
router.register(r"items", PrescriptionItemViewSet, basename="prescription-item")
router.register(r"dispensations", DispensationViewSet, basename="dispensation")

urlpatterns = [
    path("", include(router.urls)),
]
