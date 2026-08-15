from django.contrib import admin

from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):

    list_display = [
        "student",
        "course",
        "date",
        "status",
        "marked_by",
    ]

    list_filter = [
        "status",
        "course",
        "date",
    ]

    search_fields = [
        "student__user__username",
        "course__name",
        "course__code",
    ]

    ordering = [
        "-date"
    ]