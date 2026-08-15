from rest_framework.permissions import BasePermission


class CoursePermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        # Django superuser = full access
        if request.user.is_superuser:
            return True

        # Admin role = full access
        if request.user.role == "admin":
            return True

        # Teacher
        if request.user.role == "teacher":
            return True

        # Student = read only (may self-enroll)
        if request.user.role == "student":

            if view.action == "enroll":
                return request.method in [
                    "POST",
                    "GET",
                    "HEAD",
                    "OPTIONS"
                ]

            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS"
            ]

        return False

    def has_object_permission(
        self,
        request,
        view,
        obj
    ):

        # Django superuser
        if request.user.is_superuser:
            return True

        # Admin
        if request.user.role == "admin":
            return True

        # Teacher can access their own courses
        if request.user.role == "teacher":

            if obj.teacher is None:
                return False

            return obj.teacher.user == request.user

        # Student = read only (may self-enroll)
        if request.user.role == "student":

            if view.action == "enroll":
                return request.method in [
                    "POST",
                    "GET",
                    "HEAD",
                    "OPTIONS"
                ]

            return request.method in [
                "GET",
                "HEAD",
                "OPTIONS"
            ]

        return False