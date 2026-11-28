from django.contrib import admin

from .models import Lesson


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "course_offering",
        "weekday",
        "start_time",
        "end_time",
        "room",
        "lesson_type",
        "is_active",
    )

    list_filter = (
        "weekday",
        "lesson_type",
        "is_active",
    )

    search_fields = (
        "course_offering__course__name",
        "course_offering__group__name",
        "room",
    )