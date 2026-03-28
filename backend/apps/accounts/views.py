"""Views for accounts app."""

from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django_filters.rest_framework import DjangoFilterBackend

from .models import User, Pharmacist, Technician
from .serializers import (
    PharmaCareTokenObtainPairSerializer,
    UserSerializer,
    UserCreateSerializer,
    ChangePasswordSerializer,
    PharmacistSerializer,
    TechnicianSerializer,
)


class IsAdminUser(permissions.BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_admin_user or request.user.is_superuser)
        )


class PharmaCareTokenObtainPairView(TokenObtainPairView):
    """Custom login endpoint returning JWT tokens with user info."""

    serializer_class = PharmaCareTokenObtainPairSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users.
    Only admin users can create, update, or delete users.
    Regular users can view their own profile.
    """

    queryset = User.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["role", "is_active"]
    search_fields = ["email", "first_name", "last_name"]
    ordering_fields = ["created_at", "last_name"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ["create", "destroy"]:
            return [IsAdminUser()]
        if self.action in ["list"]:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_user or user.is_superuser:
            return User.objects.all()
        return User.objects.filter(id=user.id)

    @action(detail=False, methods=["get"])
    def me(self, request):
        """Return the currently authenticated user's profile."""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def change_password(self, request):
        """Change the current user's password."""
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response(
            {"message": "Password updated successfully."},
            status=status.HTTP_200_OK,
        )


class PharmacistViewSet(viewsets.ModelViewSet):
    """ViewSet for managing pharmacist profiles."""

    queryset = Pharmacist.objects.select_related("user").all()
    serializer_class = PharmacistSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["is_license_active", "can_verify_prescriptions"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return [permissions.IsAuthenticated()]


class TechnicianViewSet(viewsets.ModelViewSet):
    """ViewSet for managing technician profiles."""

    queryset = Technician.objects.select_related("user", "supervised_by").all()
    serializer_class = TechnicianSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["can_dispense", "training_completed"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminUser()]
        return [permissions.IsAuthenticated()]
