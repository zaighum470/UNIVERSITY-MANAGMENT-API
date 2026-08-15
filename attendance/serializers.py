from rest_framework import serializers

from .models import Attendance
from students.models import Student
from courses.models import Course


class AttendanceSerializer(
    serializers.ModelSerializer
):

    student_name = serializers.CharField(
        source="student.user.username",
        read_only=True
    )

    course_name = serializers.CharField(
        source="course.name",
        read_only=True
    )

    course_code = serializers.CharField(
        source="course.code",
        read_only=True
    )

    marked_by_name = serializers.CharField(
        source="marked_by.user.username",
        read_only=True
    )

    class Meta:

        model = Attendance

        fields = [
            "id",
            "student",
            "student_name",
            "course",
            "course_name",
            "course_code",
            "date",
            "status",
            "remarks",
            "marked_by",
            "marked_by_name",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "marked_by",
            "marked_by_name",
            "created_at",
            "updated_at",
        ]

    def validate_status(self, value):

        allowed = [
            "present",
            "absent",
            "late"
        ]

        if value not in allowed:
            raise serializers.ValidationError(
                "Invalid attendance status."
            )

        return value

    def validate(self, attrs):

        student = attrs.get(
            "student",
            getattr(
                self.instance,
                "student",
                None
            )
        )

        course = attrs.get(
            "course",
            getattr(
                self.instance,
                "course",
                None
            )
        )

        date = attrs.get(
            "date",
            getattr(
                self.instance,
                "date",
                None
            )
        )

        # Don't allow duplicate records
        existing = Attendance.objects.filter(
            student=student,
            course=course,
            date=date
        )

        if self.instance:
            existing = existing.exclude(
                id=self.instance.id
            )

        if existing.exists():

            raise serializers.ValidationError(
                "Attendance already exists for this student, course and date."
            )

        return attrs