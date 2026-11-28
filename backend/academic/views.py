import logging

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets

from config.pagination import CustomPagination

from .models import (
    Department,
    Faculty,
    StudentGroup,
)
from .permissions import IsAcademicManagerOrAdminOrReadOnly
from .serializers import (
    DepartmentSerializer,
    FacultySerializer,
    StudentGroupSerializer,
)


logger = logging.getLogger(__name__)


class FacultyViewSet(viewsets.ModelViewSet):
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer

    permission_classes = [
        IsAcademicManagerOrAdminOrReadOnly
    ]

    pagination_class = CustomPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        "name",
        "abbreviation",
    ]

    ordering_fields = [
        "name",
        "abbreviation",
    ]

    def perform_create(self, serializer):
        faculty = serializer.save()

        logger.info(
            "Faculty created: "
            "faculty_id=%s, name=%s, "
            "abbreviation=%s, actor=%s",
            faculty.id,
            faculty.name,
            faculty.abbreviation,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        faculty = serializer.save()

        logger.info(
            "Faculty updated: "
            "faculty_id=%s, name=%s, "
            "abbreviation=%s, actor=%s",
            faculty.id,
            faculty.name,
            faculty.abbreviation,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        faculty_id = instance.id
        faculty_name = instance.name
        abbreviation = instance.abbreviation
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Faculty deleted: "
            "faculty_id=%s, name=%s, "
            "abbreviation=%s, actor=%s",
            faculty_id,
            faculty_name,
            abbreviation,
            actor_email,
        )


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.select_related(
        "faculty"
    )

    serializer_class = DepartmentSerializer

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
        "faculty",
    ]

    search_fields = [
        "name",
        "abbreviation",
        "faculty__name",
    ]

    ordering_fields = [
        "name",
        "abbreviation",
    ]

    def perform_create(self, serializer):
        department = serializer.save()

        logger.info(
            "Department created: "
            "department_id=%s, name=%s, "
            "abbreviation=%s, faculty_id=%s, actor=%s",
            department.id,
            department.name,
            department.abbreviation,
            department.faculty_id,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        department = serializer.save()

        logger.info(
            "Department updated: "
            "department_id=%s, name=%s, "
            "abbreviation=%s, faculty_id=%s, actor=%s",
            department.id,
            department.name,
            department.abbreviation,
            department.faculty_id,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        department_id = instance.id
        department_name = instance.name
        abbreviation = instance.abbreviation
        faculty_id = instance.faculty_id
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Department deleted: "
            "department_id=%s, name=%s, "
            "abbreviation=%s, faculty_id=%s, actor=%s",
            department_id,
            department_name,
            abbreviation,
            faculty_id,
            actor_email,
        )


class StudentGroupViewSet(viewsets.ModelViewSet):
    queryset = StudentGroup.objects.select_related(
        "department",
        "department__faculty",
    )

    serializer_class = StudentGroupSerializer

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
        "course",
        "admission_year",
    ]

    search_fields = [
        "name",
        "department__name",
        "department__faculty__name",
    ]

    ordering_fields = [
        "name",
        "course",
        "admission_year",
    ]

    def perform_create(self, serializer):
        group = serializer.save()

        logger.info(
            "Student group created: "
            "group_id=%s, name=%s, "
            "department_id=%s, course=%s, "
            "admission_year=%s, actor=%s",
            group.id,
            group.name,
            group.department_id,
            group.course,
            group.admission_year,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        group = serializer.save()

        logger.info(
            "Student group updated: "
            "group_id=%s, name=%s, "
            "department_id=%s, course=%s, "
            "admission_year=%s, actor=%s",
            group.id,
            group.name,
            group.department_id,
            group.course,
            group.admission_year,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        group_id = instance.id
        group_name = instance.name
        department_id = instance.department_id
        course = instance.course
        admission_year = instance.admission_year
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Student group deleted: "
            "group_id=%s, name=%s, "
            "department_id=%s, course=%s, "
            "admission_year=%s, actor=%s",
            group_id,
            group_name,
            department_id,
            course,
            admission_year,
            actor_email,
        )