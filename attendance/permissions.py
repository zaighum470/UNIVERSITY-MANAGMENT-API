from rest_framework.permissions import BasePermission


class AttendancePermission(BasePermission):

    def has_permission(
        self,
        request,
        view
    ):

        if not request.user.is_authenticated:
            return False

        # Superuser
        if request.user.is_superuser:
            return True

        # Admin
        if request.user.role == "admin":
            return True

        # Teacher
        if request.user.role == "teacher":
            return True

        # Student
        if request.user.role == "student":

            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS"
            ]

        return False