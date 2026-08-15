from rest_framework.permissions import BasePermission
class TeacherRegisterPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role in ("admin"):
            return True

        return False


class TeacherPermission(BasePermission):

    TEACHER_ALLOWED_ACTIONS = {"me", "my_students"}
    SAFE_ME_METHODS = {"GET", "PATCH"}

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role == "admin":
            return True

        if request.user.role == "teacher":

            if view.action not in self.TEACHER_ALLOWED_ACTIONS:
                return False

            if view.action == "me":
                if request.method not in self.SAFE_ME_METHODS:
                    return False

            return True

        return False
