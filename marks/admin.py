from django.contrib import admin

from .models import Mark


@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "student",
        "course",
        "exam_type",
        "marks_obtained",
        "total_marks",
        "recorded_by",
        "created_at",
    ]

    list_filter = [
        "exam_type",
        "course",
    ]

    search_fields = [
        "student__user__username",
        "course__code",
    ]
