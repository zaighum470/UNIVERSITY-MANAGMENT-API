from rest_framework.permissions import BasePermission


class StudentRegisterPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role in ("admin", "teacher"):
            return True

        return False


class StudentPermission(BasePermission):

    SAFE_ME_METHODS = {"GET", "PATCH"}

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        if request.user.role == "admin":
            return True

        if request.user.role == "student":

            if view.action != "me":
                return False

            if request.method not in self.SAFE_ME_METHODS:
                return False

            return True

        return False
