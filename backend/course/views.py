import logging

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets

from academic.permissions import (
    IsAcademicManagerOrAdminOrReadOnly,
)
from config.pagination import CustomPagination
from user.models import StudentProfile, User

from .models import Course, CourseOffering
from .serializers import (
    CourseOfferingSerializer,
    CourseSerializer,
)


logger = logging.getLogger(__name__)


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related(
        "department",
    )

    serializer_class = CourseSerializer

    permission_classes = [
        IsAcademicManagerOrAdminOrReadOnly
    ]

    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "department",
        "is_active",
    ]

    search_fields = [
        "code",
        "name",
        "department__name",
    ]

    ordering_fields = [
        "code",
        "name",
        "credits",
    ]

    def perform_create(self, serializer):
        course = serializer.save()

        logger.info(
            "Course created: "
            "course_id=%s, code=%s, name=%s, "
            "department_id=%s, credits=%s, actor=%s",
            course.id,
            course.code,
            course.name,
            course.department_id,
            course.credits,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        course = serializer.save()

        logger.info(
            "Course updated: "
            "course_id=%s, code=%s, name=%s, "
            "department_id=%s, credits=%s, actor=%s",
            course.id,
            course.code,
            course.name,
            course.department_id,
            course.credits,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        course_id = instance.id
        course_code = instance.code
        course_name = instance.name
        department_id = instance.department_id
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Course deleted: "
            "course_id=%s, code=%s, name=%s, "
            "department_id=%s, actor=%s",
            course_id,
            course_code,
            course_name,
            department_id,
            actor_email,
        )


class CourseOfferingViewSet(viewsets.ModelViewSet):
    queryset = (
        CourseOffering.objects
        .select_related(
            "course",
            "course__department",
            "teacher",
            "teacher__user",
            "group",
            "group__department",
        )
    )

    serializer_class = CourseOfferingSerializer

    permission_classes = [
        IsAcademicManagerOrAdminOrReadOnly
    ]

    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "course",
        "teacher",
        "group",
        "semester",
        "academic_year",
        "is_active",
    ]

    search_fields = [
        "course__name",
        "course__code",
        "group__name",
        "teacher__user__first_name",
        "teacher__user__last_name",
    ]

    ordering_fields = [
        "academic_year",
        "semester",
    ]

    ordering = [
        "academic_year",
        "semester",
        "id",
    ]

    # =====================================================
    # ROLE-BASED DATA ACCESS
    # =====================================================

    def get_queryset(self):
        queryset = super().get_queryset()

        user = self.request.user

        if not user.is_authenticated:
            return queryset.none()

        # -------------------------------------------------
        # ADMIN / ACADEMIC MANAGER
        # Can see all course offerings.
        # -------------------------------------------------

        if (
            user.is_superuser
            or user.role
            in (
                User.Role.ADMIN,
                User.Role.ACADEMIC_MANAGER,
            )
        ):
            return queryset

        # -------------------------------------------------
        # TEACHER
        # Can see only offerings assigned to this teacher.
        #
        # We filter through teacher.user instead of using
        # user.teacher_profile directly. This makes the
        # relation explicit and avoids mixing User IDs with
        # TeacherProfile IDs.
        # -------------------------------------------------

        if user.role == User.Role.TEACHER:
            return queryset.filter(
                teacher__user=user,
            )

        # -------------------------------------------------
        # STUDENT
        # Can see only offerings for their current group.
        # -------------------------------------------------

        if user.role == User.Role.STUDENT:
            group_id = (
                StudentProfile.objects
                .filter(
                    user=user,
                )
                .values_list(
                    "group_id",
                    flat=True,
                )
                .first()
            )

            if group_id is None:
                return queryset.none()

            return queryset.filter(
                group_id=group_id,
            )

        return queryset.none()

    # =====================================================
    # CREATE
    # =====================================================

    def perform_create(self, serializer):
        offering = serializer.save()

        logger.info(
            "Course offering created: "
            "offering_id=%s, course_id=%s, "
            "teacher_id=%s, group_id=%s, "
            "semester=%s, academic_year=%s, actor=%s",
            offering.id,
            offering.course_id,
            offering.teacher_id,
            offering.group_id,
            offering.semester,
            offering.academic_year,
            self.request.user.email,
        )

    # =====================================================
    # UPDATE
    # =====================================================

    def perform_update(self, serializer):
        offering = serializer.save()

        logger.info(
            "Course offering updated: "
            "offering_id=%s, course_id=%s, "
            "teacher_id=%s, group_id=%s, "
            "semester=%s, academic_year=%s, actor=%s",
            offering.id,
            offering.course_id,
            offering.teacher_id,
            offering.group_id,
            offering.semester,
            offering.academic_year,
            self.request.user.email,
        )

    # =====================================================
    # DELETE
    # =====================================================

    def perform_destroy(self, instance):
        offering_id = instance.id
        course_id = instance.course_id
        teacher_id = instance.teacher_id
        group_id = instance.group_id
        semester = instance.semester
        academic_year = instance.academic_year
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Course offering deleted: "
            "offering_id=%s, course_id=%s, "
            "teacher_id=%s, group_id=%s, "
            "semester=%s, academic_year=%s, actor=%s",
            offering_id,
            course_id,
            teacher_id,
            group_id,
            semester,
            academic_year,
            actor_email,
        )