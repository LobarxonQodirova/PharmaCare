"""URL configuration for accounts app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    PharmaCareTokenObtainPairView,
    UserViewSet,
    PharmacistViewSet,
    TechnicianViewSet,
)

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")
router.register(r"pharmacists", PharmacistViewSet, basename="pharmacist")
router.register(r"technicians", TechnicianViewSet, basename="technician")

urlpatterns = [
    path("login/", PharmaCareTokenObtainPairView.as_view(), name="token_obtain"),
    path("refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("register/", UserViewSet.as_view({"post": "create"}), name="user_register"),
    path("", include(router.urls)),
]
