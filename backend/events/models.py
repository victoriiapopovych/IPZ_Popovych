from django.conf import settings
from django.db import models


class UniversityEvent(models.Model):
    class Category(models.TextChoices):
        EDUCATION = "education", "Education"
        CONFERENCE = "conference", "Conference"
        DEADLINE = "deadline", "Deadline"
        HOLIDAY = "holiday", "Holiday"
        SPORT = "sport", "Sport"
        CULTURE = "culture", "Culture"
        OTHER = "other", "Other"

    title = models.CharField(
        max_length=255,
    )

    description = models.TextField()

    location = models.CharField(
        max_length=255,
        blank=True,
    )

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER,
    )

    starts_at = models.DateTimeField()

    ends_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    is_important = models.BooleanField(
        default=False,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_events",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "starts_at",
        ]

    def __str__(self):
        return self.title