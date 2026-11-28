from rest_framework.permissions import BasePermission, SAFE_METHODS

from user.models import User


class IsAcademicManagerOrAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if (
            request.method in SAFE_METHODS
            and request.user.is_authenticated
        ):
            return True

        user = request.user

        return (
            user.is_authenticated
            and (
                user.is_superuser
                or user.role in [
                    User.Role.ACADEMIC_MANAGER,
                    User.Role.ADMIN,
                ]
            )
        )