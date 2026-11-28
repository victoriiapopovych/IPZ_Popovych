from rest_framework.permissions import BasePermission

from .models import User


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        user = request.user

        return (
            user.is_authenticated
            and (
                user.is_superuser
                or user.role == User.Role.ADMIN
            )
        )


class CanUpdateUser(BasePermission):
    def has_object_permission(
        self,
        request,
        view,
        obj,
    ):
        user = request.user

        if not user.is_authenticated:
            return False

        if (
            user.is_superuser
            or user.role == User.Role.ADMIN
        ):
            return True

        return obj == user