from django.contrib import admin

from .models import Assignment, Grade


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "course_offering",
        "assignment_type",
        "max_score",
        "due_date",
    )

    list_filter = (
        "assignment_type",
        "course_offering",
    )

    search_fields = (
        "title",
        "course_offering__course__name",
    )


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "assignment",
        "score",
        "graded_by",
        "created_at",
    )

    list_filter = (
        "assignment",
        "graded_by",
    )

    search_fields = (
        "student__user__first_name",
        "student__user__last_name",
        "student__student_number",
        "assignment__title",
    )