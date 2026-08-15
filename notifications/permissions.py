from rest_framework.permissions import BasePermission


class NotificationPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role == "admin":
            return True

        if request.user.role in [
            "teacher",
            "student",
        ]:
            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS",
                "POST",
            ]

        return False

    def has_object_permission(self, request, view, obj):

        if request.user.is_superuser or request.user.role == "admin":
            return True

        return obj.recipient == request.user
