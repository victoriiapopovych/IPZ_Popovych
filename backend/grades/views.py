import logging

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets

from audit.models import AuditLog
from config.pagination import CustomPagination
from user.models import User

from .models import Assignment, Grade
from .permissions import CanManageGradesOrReadOnly
from .serializers import (
    AssignmentSerializer,
    GradeSerializer,
)


logger = logging.getLogger(__name__)


class AssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = AssignmentSerializer

    permission_classes = [
        CanManageGradesOrReadOnly
    ]

    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "course_offering",
        "assignment_type",
    ]

    search_fields = [
        "title",
        "course_offering__course__name",
        "course_offering__group__name",
    ]

    ordering_fields = [
        "title",
        "due_date",
        "max_score",
    ]

    def get_queryset(self):
        user = self.request.user

        queryset = Assignment.objects.select_related(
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
            or user.role == User.Role.ADMIN
        ):
            return queryset

        if user.role == User.Role.STUDENT:
            try:
                group = user.student_profile.group

            except Exception:
                logger.warning(
                    "Student has no profile while requesting "
                    "assignments: user_id=%s, email=%s",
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
                    "assignments: user_id=%s, email=%s",
                    user.id,
                    user.email,
                )

                return queryset.none()

            return queryset.filter(
                course_offering__teacher=teacher
            )

        return queryset.none()

    def perform_create(self, serializer):
        assignment = serializer.save()

        logger.info(
            "Assignment created: "
            "assignment_id=%s, title=%s, "
            "course_offering_id=%s, actor=%s",
            assignment.id,
            assignment.title,
            assignment.course_offering_id,
            self.request.user.email,
        )

    def perform_update(self, serializer):
        assignment = serializer.save()

        logger.info(
            "Assignment updated: "
            "assignment_id=%s, title=%s, "
            "course_offering_id=%s, actor=%s",
            assignment.id,
            assignment.title,
            assignment.course_offering_id,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        assignment_id = instance.id
        assignment_title = instance.title
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Assignment deleted: "
            "assignment_id=%s, title=%s, actor=%s",
            assignment_id,
            assignment_title,
            actor_email,
        )


class GradeViewSet(viewsets.ModelViewSet):
    serializer_class = GradeSerializer

    permission_classes = [
        CanManageGradesOrReadOnly
    ]

    pagination_class = CustomPagination

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "assignment",
        "student",
        "assignment__course_offering",
    ]

    search_fields = [
        "student__user__first_name",
        "student__user__last_name",
        "student__student_number",
        "assignment__title",
        "assignment__course_offering__course__name",
    ]

    ordering_fields = [
        "score",
        "created_at",
        "updated_at",
    ]

    ordering = [
        "-created_at",
    ]

    def get_queryset(self):
        user = self.request.user

        queryset = Grade.objects.select_related(
            "assignment",
            "assignment__course_offering",
            "assignment__course_offering__course",
            "assignment__course_offering__teacher",
            "student",
            "student__user",
            "graded_by",
            "graded_by__user",
        )

        if not user.is_authenticated:
            return queryset.none()

        if (
            user.is_superuser
            or user.role == User.Role.ADMIN
        ):
            return queryset

        if user.role == User.Role.STUDENT:
            try:
                student = user.student_profile

            except Exception:
                logger.warning(
                    "Student has no profile while requesting "
                    "grades: user_id=%s, email=%s",
                    user.id,
                    user.email,
                )

                return queryset.none()

            return queryset.filter(
                student=student
            )

        if user.role == User.Role.TEACHER:
            try:
                teacher = user.teacher_profile

            except Exception:
                logger.warning(
                    "Teacher has no profile while requesting "
                    "grades: user_id=%s, email=%s",
                    user.id,
                    user.email,
                )

                return queryset.none()

            return queryset.filter(
                assignment__course_offering__teacher=teacher
            )

        return queryset.none()

    def perform_create(self, serializer):
        user = self.request.user

        if user.role == User.Role.TEACHER:
            grade = serializer.save(
                graded_by=user.teacher_profile
            )
        else:
            grade = serializer.save()

        AuditLog.objects.create(
            user=user,
            action=AuditLog.Action.GRADE_CREATED,
            description=(
                f"Grade {grade.score} was created "
                f"for student "
                f"{grade.student.student_number} "
                f"for assignment "
                f"'{grade.assignment.title}'."
            ),
        )

        logger.info(
            "Grade created: "
            "grade_id=%s, assignment_id=%s, "
            "student_id=%s, score=%s, actor=%s",
            grade.id,
            grade.assignment_id,
            grade.student_id,
            grade.score,
            user.email,
        )

    def perform_update(self, serializer):
        user = self.request.user

        old_grade = self.get_object()
        old_score = old_grade.score

        if user.role == User.Role.TEACHER:
            grade = serializer.save(
                graded_by=user.teacher_profile
            )
        else:
            grade = serializer.save()

        AuditLog.objects.create(
            user=user,
            action=AuditLog.Action.GRADE_UPDATED,
            description=(
                f"Grade for student "
                f"{grade.student.student_number} "
                f"was updated from {old_score} "
                f"to {grade.score} "
                f"for assignment "
                f"'{grade.assignment.title}'."
            ),
        )

        logger.info(
            "Grade updated: "
            "grade_id=%s, assignment_id=%s, "
            "student_id=%s, old_score=%s, "
            "new_score=%s, actor=%s",
            grade.id,
            grade.assignment_id,
            grade.student_id,
            old_score,
            grade.score,
            user.email,
        )

    def perform_destroy(self, instance):
        grade_id = instance.id
        assignment_id = instance.assignment_id
        student_id = instance.student_id
        score = instance.score
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "Grade deleted: "
            "grade_id=%s, assignment_id=%s, "
            "student_id=%s, score=%s, actor=%s",
            grade_id,
            assignment_id,
            student_id,
            score,
            actor_email,
        )