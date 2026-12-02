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
    AdminUserCreateSerializer,
    ChangeRoleSerializer,
    CustomTokenObtainPairSerializer,
    RegisterSerializer,
    StudentAcademicManagerSerializer,
    StudentAcademicUpdateSerializer,
    StudentPublicSerializer,
    UserDetailSerializer,
    UserListSerializer,
)


logger = logging.getLogger(__name__)


class RegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()

        if user.is_superuser:
            return Response(
                {
                    "detail": "Superuser cannot be deleted."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if user.id == request.user.id:
            return Response(
                {
                    "detail": "You cannot delete your own account."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().destroy(
            request,
            *args,
            **kwargs,
        )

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
        "email",
        "first_name",
        "last_name",
        "student_profile__student_number",
    ]

    ordering_fields = [
        "first_name",
        "last_name",
        "student_profile__student_number",
    ]

    ordering = [
        "last_name",
        "first_name",
    ]

    def get_serializer_class(self):
        user = self.request.user

        if (
            user.is_authenticated
            and (
                user.is_superuser
                or user.role in [
                    User.Role.ACADEMIC_MANAGER,
                    User.Role.ADMIN,
                ]
            )
        ):
            return StudentAcademicManagerSerializer

        return StudentPublicSerializer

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
                "student_profile__group__department",
            )
        )

    @action(
        detail=True,
        methods=["patch"],
        permission_classes=[IsAuthenticated],
        url_path="academic",
    )
    def academic(self, request, pk=None):
        actor = request.user

        if not (
            actor.is_superuser
            or actor.role in [
                User.Role.ACADEMIC_MANAGER,
                User.Role.ADMIN,
            ]
        ):
            return Response(
                {
                    "detail":
                        "Only an academic manager or administrator "
                        "can update student academic data."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        student = self.get_object()

        try:
            profile = student.student_profile
        except Exception:
            logger.exception(
                "Student profile missing: user_id=%s",
                student.id,
            )

            return Response(
                {
                    "detail":
                        "Student profile does not exist."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = StudentAcademicUpdateSerializer(
            profile,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(
            raise_exception=True
        )
        serializer.save()

        AuditLog.objects.create(
            user=actor,
            action=AuditLog.Action.PROFILE_UPDATED,
            description=(
                "Academic data updated for student "
                f"{student.email}: "
                f"student_number={profile.student_number}, "
                f"group_id={profile.group_id}."
            ),
        )

        logger.info(
            "Student academic data updated: "
            "student_user_id=%s, profile_id=%s, "
            "student_number=%s, group_id=%s, actor=%s",
            student.id,
            profile.id,
            profile.student_number,
            profile.group_id,
            actor.email,
        )

        student = (
            self.get_queryset()
            .get(pk=student.pk)
        )

        response_serializer = (
            StudentAcademicManagerSerializer(
                student,
                context={
                    "request": request,
                },
            )
        )

        return Response(
            response_serializer.data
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

        if self.action == "create":
            return AdminUserCreateSerializer

        return UserDetailSerializer

    def get_permissions(self):
        if self.action == "list":
            return [IsAuthenticated()]

        if self.action in [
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

        queryset = (
            User.objects
            .select_related(
                "student_profile",
                "student_profile__group",
                "teacher_profile",
                "teacher_profile__department",
            )
        )

        if (
            user.is_superuser
            or user.role == User.Role.ADMIN
        ):
            return queryset

        if user.role == User.Role.ACADEMIC_MANAGER:
            return queryset.filter(
                role__in=[
                    User.Role.STUDENT,
                    User.Role.TEACHER,
                ],
                is_active=True,
                is_blocked=False,
            )

        return queryset.filter(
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

        if user.id == request.user.id:
            return Response(
                {
                    "detail":
                        "You cannot block your own account."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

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
        detail=False,
        methods=["get"],
        permission_classes=[IsAdminRole],
        url_path="audit-log",
    )
    def audit_log(self, request):
        queryset = (
            AuditLog.objects
            .select_related("user")
            .order_by("-created_at")
        )

        action_value = (
            request.query_params
            .get("action")
        )

        search = (
            request.query_params
            .get("search")
        )

        if action_value:
            queryset = queryset.filter(
                action=action_value
            )

        if search:
            from django.db.models import Q

            queryset = queryset.filter(
                Q(description__icontains=search)
                | Q(user__email__icontains=search)
                | Q(user__first_name__icontains=search)
                | Q(user__last_name__icontains=search)
            )

        try:
            page_size = int(
                request.query_params.get(
                    "page_size",
                    200,
                )
            )
        except (TypeError, ValueError):
            page_size = 200

        page_size = max(
            1,
            min(
                page_size,
                500,
            ),
        )

        total = queryset.count()

        logs = queryset[:page_size]

        results = []

        for log in logs:
            user = log.user

            actor_name = None
            actor_email = None

            if user is not None:
                actor_name = (
                    f"{user.first_name} {user.last_name}"
                    .strip()
                    or user.email
                )
                actor_email = user.email

            try:
                action_display = (
                    log.get_action_display()
                )
            except AttributeError:
                action_display = log.action

            results.append(
                {
                    "id": log.id,
                    "action": log.action,
                    "action_display": action_display,
                    "description": log.description,
                    "created_at": log.created_at,
                    "user_id": (
                        user.id
                        if user is not None
                        else None
                    ),
                    "user_name": actor_name,
                    "user_email": actor_email,
                }
            )

        return Response(
            {
                "count": total,
                "results": results,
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

        if user.id == request.user.id:
            return Response(
                {
                    "detail":
                        "You cannot change your own role."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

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
