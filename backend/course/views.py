import logging

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets

from academic.permissions import (
    IsAcademicManagerOrAdminOrReadOnly,
)
from config.pagination import CustomPagination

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
    queryset = CourseOffering.objects.select_related(
        "course",
        "teacher",
        "teacher__user",
        "group",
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