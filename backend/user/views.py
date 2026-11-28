import logging

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import (
    filters,
    generics,
    status,
    viewsets,
)
from rest_framework.decorators import action
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response

from rest_framework_simplejwt.views import TokenObtainPairView

from audit.models import AuditLog
from config.pagination import CustomPagination

from .models import User
from .permissions import (
    CanUpdateUser,
    IsAdminRole,
)
from .serializers import (
    ChangeRoleSerializer,
    CustomTokenObtainPairSerializer,
    RegisterSerializer,
    StudentPublicSerializer,
    UserDetailSerializer,
    UserListSerializer,
)


logger = logging.getLogger(__name__)


class RegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()

        logger.info(
            "New student registered: id=%s, email=%s",
            user.id,
            user.email,
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class MeAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = UserDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def perform_update(self, serializer):
        user = serializer.save()

        logger.info(
            "User profile updated: id=%s, email=%s",
            user.id,
            user.email,
        )


class StudentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StudentPublicSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student_profile__group",
    ]

    search_fields = [
        "first_name",
        "last_name",
        "student_profile__student_number",
    ]

    ordering_fields = [
        "first_name",
        "last_name",
    ]

    ordering = [
        "last_name",
        "first_name",
    ]

    def get_queryset(self):
        return (
            User.objects
            .filter(
                role=User.Role.STUDENT,
                is_active=True,
                is_blocked=False,
            )
            .select_related(
                "student_profile",
                "student_profile__group",
            )
        )


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "role",
        "is_active",
        "is_blocked",
    ]

    search_fields = [
        "email",
        "first_name",
        "last_name",
    ]

    ordering_fields = [
        "email",
        "first_name",
        "last_name",
        "date_joined",
    ]

    def get_serializer_class(self):
        if self.action == "list":
            return UserListSerializer

        return UserDetailSerializer

    def get_permissions(self):
        if self.action in [
            "list",
            "create",
            "destroy",
        ]:
            return [IsAdminRole()]

        if self.action in [
            "update",
            "partial_update",
        ]:
            return [
                IsAuthenticated(),
                CanUpdateUser(),
            ]

        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return User.objects.none()

        if (
            user.is_superuser
            or user.role == User.Role.ADMIN
        ):
            return User.objects.all()

        return User.objects.filter(
            id=user.id
        )

    def perform_create(self, serializer):
        user = serializer.save()

        logger.info(
            "User created by administrator: "
            "id=%s, email=%s, actor=%s",
            user.id,
            user.email,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        user = serializer.save()

        logger.info(
            "User updated: "
            "id=%s, email=%s, actor=%s",
            user.id,
            user.email,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        user_id = instance.id
        user_email = instance.email
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "User deleted: "
            "id=%s, email=%s, actor=%s",
            user_id,
            user_email,
            actor_email,
        )

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAdminRole],
    )
    def block(self, request, pk=None):
        user = self.get_object()

        if user.is_superuser:
            logger.warning(
                "Attempt to block superuser: "
                "target_id=%s, actor=%s",
                user.id,
                request.user.email,
            )

            return Response(
                {
                    "detail": "Superuser cannot be blocked."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if user.is_blocked:
            return Response(
                {
                    "detail": "User is already blocked."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.is_blocked = True
        user.save(
            update_fields=["is_blocked"]
        )

        AuditLog.objects.create(
            user=request.user,
            action=AuditLog.Action.USER_BLOCKED,
            description=(
                f"User {user.email} was blocked."
            ),
        )

        logger.warning(
            "User blocked: "
            "target_id=%s, target_email=%s, actor=%s",
            user.id,
            user.email,
            request.user.email,
        )

        return Response(
            {
                "detail": "User blocked successfully."
            }
        )

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAdminRole],
    )
    def unblock(self, request, pk=None):
        user = self.get_object()

        if not user.is_blocked:
            return Response(
                {
                    "detail": "User is not blocked."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.is_blocked = False
        user.save(
            update_fields=["is_blocked"]
        )

        AuditLog.objects.create(
            user=request.user,
            action=AuditLog.Action.USER_UNBLOCKED,
            description=(
                f"User {user.email} was unblocked."
            ),
        )

        logger.info(
            "User unblocked: "
            "target_id=%s, target_email=%s, actor=%s",
            user.id,
            user.email,
            request.user.email,
        )

        return Response(
            {
                "detail": "User unblocked successfully."
            }
        )

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAdminRole],
        url_path="change-role",
    )
    def change_role(self, request, pk=None):
        user = self.get_object()

        if user.is_superuser:
            logger.warning(
                "Attempt to change superuser role: "
                "target_id=%s, actor=%s",
                user.id,
                request.user.email,
            )

            return Response(
                {
                    "detail":
                        "Superuser role cannot be changed."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ChangeRoleSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        old_role = user.role
        new_role = serializer.validated_data["role"]

        if old_role == new_role:
            return Response(
                {
                    "detail":
                        "User already has this role."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.role = new_role
        user.save(
            update_fields=["role"]
        )

        AuditLog.objects.create(
            user=request.user,
            action=AuditLog.Action.ROLE_CHANGED,
            description=(
                f"Role for {user.email} changed "
                f"from {old_role} to {new_role}."
            ),
        )

        logger.warning(
            "User role changed: "
            "target_id=%s, target_email=%s, "
            "old_role=%s, new_role=%s, actor=%s",
            user.id,
            user.email,
            old_role,
            new_role,
            request.user.email,
        )

        return Response(
            {
                "id": user.id,
                "email": user.email,
                "role": user.role,
            }
        )