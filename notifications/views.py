from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter,
)

from .models import Notification
from .serializers import NotificationSerializer
from .permissions import NotificationPermission
from student_api.cache_mixin import CacheMixin


class NotificationViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "notifications"

    queryset = Notification.objects.select_related(
        "recipient",
    )

    serializer_class = NotificationSerializer

    permission_classes = [
        NotificationPermission,
    ]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "notification_type",
        "is_read",
        "recipient",
    ]

    search_fields = [
        "title",
        "message",
        "recipient__username",
    ]

    ordering_fields = [
        "created_at",
    ]

    def get_queryset(self):

        user = self.request.user

        if user.is_superuser or user.role == "admin":
            return self.queryset

        return self.queryset.filter(
            recipient=user,
        )

    def perform_create(self, serializer):

        serializer.save()

    @action(
        detail=False,
        methods=["get"],
        url_path="mine",
    )
    def mine(self, request):

        qs = self.get_queryset().filter(
            recipient=request.user,
        )

        serializer = self.get_serializer(
            qs,
            many=True,
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["post"],
        url_path="mark-read",
    )
    def mark_read(self, request, pk=None):

        notification = self.get_object()

        notification.is_read = True
        notification.save()

        serializer = self.get_serializer(notification)

        return Response(serializer.data)

    @action(
        detail=False,
        methods=["post"],
        url_path="mark-all-read",
    )
    def mark_all_read(self, request):

        updated = self.get_queryset().filter(
            recipient=request.user,
            is_read=False,
        ).update(is_read=True)

        return Response(
            {"updated": updated},
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="unread-count",
    )
    def unread_count(self, request):

        count = self.get_queryset().filter(
            recipient=request.user,
            is_read=False,
        ).count()

        return Response(
            {"unread": count},
            status=status.HTTP_200_OK,
        )
