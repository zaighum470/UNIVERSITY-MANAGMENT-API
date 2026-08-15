from django.contrib import admin

from .models import Assignment, Submission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "title",
        "course",
        "created_by",
        "due_date",
        "total_marks",
    ]

    list_filter = [
        "course",
    ]

    search_fields = [
        "title",
        "course__code",
    ]


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "assignment",
        "student",
        "status",
        "marks_awarded",
        "submitted_at",
    ]

    list_filter = [
        "status",
    ]

    search_fields = [
        "assignment__title",
        "student__user__username",
    ]
