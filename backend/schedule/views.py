import logging

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets

from config.pagination import CustomPagination
from user.models import User

from .models import Lesson
from .permissions import CanManageScheduleOrReadOnly
from .serializers import LessonSerializer


logger = logging.getLogger(__name__)


class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer

    permission_classes = [
        CanManageScheduleOrReadOnly
    ]

    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "weekday",
        "lesson_type",
        "room",
        "is_active",
        "course_offering__course",
        "course_offering__group",
        "course_offering__teacher",
    ]

    search_fields = [
        "course_offering__course__name",
        "course_offering__course__code",
        "course_offering__group__name",
        "course_offering__teacher__user__first_name",
        "course_offering__teacher__user__last_name",
        "room",
    ]

    ordering_fields = [
        "weekday",
        "start_time",
        "end_time",
    ]

    ordering = [
        "weekday",
        "start_time",
    ]

    def get_queryset(self):
        user = self.request.user

        queryset = Lesson.objects.select_related(
            "course_offering",
            "course_offering__course",
            "course_offering__group",
            "course_offering__teacher",
            "course_offering__teacher__user",
        )

        if not user.is_authenticated:
            return queryset.none()

        if (
            user.is_superuser
            or user.role in [
                User.Role.ADMIN,
                User.Role.ACADEMIC_MANAGER,
            ]
        ):
            return queryset

        if user.role == User.Role.STUDENT:
            try:
                group = user.student_profile.group

            except Exception:
                logger.warning(
                    "Student has no profile while requesting "
                    "schedule: user_id=%s, email=%s",
                    user.id,
                    user.email,
                )

                return queryset.none()

            return queryset.filter(
                course_offering__group=group
            )

        if user.role == User.Role.TEACHER:
            try:
                teacher = user.teacher_profile

            except Exception:
                logger.warning(
                    "Teacher has no profile while requesting "
                    "schedule: user_id=%s, email=%s",
                    user.id,
                    user.email,
                )

                return queryset.none()

            return queryset.filter(
                course_offering__teacher=teacher
            )

        return queryset.none()

    def perform_create(self, serializer):
        lesson = serializer.save()

        logger.info(
            "Lesson created: "
            "lesson_id=%s, course_offering_id=%s, "
            "weekday=%s, start_time=%s, "
            "end_time=%s, room=%s, actor=%s",
            lesson.id,
            lesson.course_offering_id,
            lesson.weekday,
            lesson.start_time,
            lesson.end_time,
            lesson.room,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        lesson = serializer.save()

        logger.info(
            "Lesson updated: "
            "lesson_id=%s, course_offering_id=%s, "
            "weekday=%s, start_time=%s, "
            "end_time=%s, room=%s, actor=%s",
            lesson.id,
            lesson.course_offering_id,
            lesson.weekday,
            lesson.start_time,
            lesson.end_time,
            lesson.room,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        lesson_id = instance.id
        course_offering_id = instance.course_offering_id
        weekday = instance.weekday
        start_time = instance.start_time
        end_time = instance.end_time
        room = instance.room
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Lesson deleted: "
            "lesson_id=%s, course_offering_id=%s, "
            "weekday=%s, start_time=%s, "
            "end_time=%s, room=%s, actor=%s",
            lesson_id,
            course_offering_id,
            weekday,
            start_time,
            end_time,
            room,
            actor_email,
        )