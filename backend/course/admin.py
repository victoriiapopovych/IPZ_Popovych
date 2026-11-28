from django.contrib import admin

from .models import Course, CourseOffering


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "code",
        "name",
        "department",
        "credits",
        "is_active",
    )

    search_fields = (
        "code",
        "name",
    )

    list_filter = (
        "department",
        "is_active",
    )


@admin.register(CourseOffering)
class CourseOfferingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "course",
        "teacher",
        "group",
        "semester",
        "academic_year",
        "is_active",
    )

    search_fields = (
        "course__name",
        "course__code",
        "group__name",
        "teacher__user__first_name",
        "teacher__user__last_name",
    )

    list_filter = (
        "semester",
        "academic_year",
        "group",
        "is_active",
    )