from django.contrib import admin

from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "name",
        "code",
        "teacher",
        "credits",
        "created_at"
    ]

    search_fields = [
        "name",
        "code"
    ]

    list_filter = [
        "credits"
    ]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):

    list_display = [
        "student",
        "course",
        "is_active",
        "enrolled_at"
    ]

    list_filter = [
        "is_active"
    ]

    search_fields = [
        "student__user__username",
        "course__name"
    ]