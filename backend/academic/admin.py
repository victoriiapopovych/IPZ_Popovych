from django.contrib import admin

from .models import Faculty, Department, StudentGroup


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "abbreviation",
    )

    search_fields = (
        "name",
        "abbreviation",
    )


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "abbreviation",
        "faculty",
    )

    search_fields = (
        "name",
        "abbreviation",
    )

    list_filter = (
        "faculty",
    )


@admin.register(StudentGroup)
class StudentGroupAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "department",
        "course",
        "admission_year",
    )

    search_fields = (
        "name",
    )

    list_filter = (
        "department",
        "course",
        "admission_year",
    )