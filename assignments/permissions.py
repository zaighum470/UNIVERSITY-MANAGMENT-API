from rest_framework.permissions import BasePermission


class AssignmentPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role == "admin":
            return True

        if request.user.role == "teacher":
            return True

        if request.user.role == "student":
            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS",
            ]

        return False


class SubmissionPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role == "admin":
            return True

        if request.user.role == "teacher":
            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS",
                "PATCH",
            ]

        if request.user.role == "student":
            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS",
                "POST",
            ]

        return False
