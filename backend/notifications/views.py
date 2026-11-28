from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from config.pagination import CustomPagination
from user.models import User

from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        "title",
        "message",
    ]

    ordering_fields = [
        "created_at",
    ]

    ordering = [
        "-created_at",
    ]

    def get_queryset(self):
        user = self.request.user

        queryset = Notification.objects.select_related(
            "user",
            "related_event",
        )

        if (
            user.is_superuser
            or user.role == User.Role.ADMIN
        ):
            return queryset

        return queryset.filter(
            user=user
        )

    @action(
        detail=True,
        methods=["patch"],
        url_path="read",
    )
    def mark_as_read(self, request, pk=None):
        notification = self.get_object()

        notification.is_read = True
        notification.save(
            update_fields=["is_read"]
        )

        return Response(
            self.get_serializer(notification).data,
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["patch"],
        url_path="read-all",
    )
    def mark_all_as_read(self, request):
        self.get_queryset().filter(
            is_read=False,
        ).update(
            is_read=True
        )

        return Response(
            {
                "detail":
                    "All notifications marked as read."
            }
        )