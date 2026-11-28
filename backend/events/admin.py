from django.contrib import admin

from .models import UniversityEvent


@admin.register(UniversityEvent)
class UniversityEventAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "category",
        "starts_at",
        "location",
        "is_important",
        "created_by",
    )

    list_filter = (
        "category",
        "is_important",
    )

    search_fields = (
        "title",
        "description",
        "location",
    )