import logging

from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets

from academic.permissions import (
    IsAcademicManagerOrAdminOrReadOnly,
)
from audit.models import AuditLog
from config.pagination import CustomPagination
from notifications.services import (
    notify_students_about_event,
)

from .models import UniversityEvent
from .serializers import UniversityEventSerializer


logger = logging.getLogger(__name__)


class UniversityEventViewSet(viewsets.ModelViewSet):
    queryset = UniversityEvent.objects.select_related(
        "created_by",
    )

    serializer_class = UniversityEventSerializer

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
        "category",
        "is_important",
    ]

    search_fields = [
        "title",
        "description",
        "location",
    ]

    ordering_fields = [
        "starts_at",
        "created_at",
        "title",
    ]

    ordering = [
        "starts_at",
    ]

    def perform_create(self, serializer):
        event = serializer.save(
            created_by=self.request.user
        )

        AuditLog.objects.create(
            user=self.request.user,
            action=AuditLog.Action.EVENT_CREATED,
            description=(
                f"University event '{event.title}' "
                f"was created."
            ),
        )

        logger.info(
            "University event created: "
            "event_id=%s, title=%s, "
            "category=%s, important=%s, actor=%s",
            event.id,
            event.title,
            event.category,
            event.is_important,
            self.request.user.email,
        )

        transaction.on_commit(
            lambda: notify_students_about_event(event)
        )

        logger.info(
            "Event notification task registered: "
            "event_id=%s",
            event.id,
        )

    def perform_update(self, serializer):
        event = serializer.save()

        logger.info(
            "University event updated: "
            "event_id=%s, title=%s, "
            "category=%s, important=%s, actor=%s",
            event.id,
            event.title,
            event.category,
            event.is_important,
            self.request.user.email,
        )

    def perform_destroy(self, instance):
        event_id = instance.id
        event_title = instance.title
        actor_email = self.request.user.email

        instance.delete()

        logger.warning(
            "University event deleted: "
            "event_id=%s, title=%s, actor=%s",
            event_id,
            event_title,
            actor_email,
        )