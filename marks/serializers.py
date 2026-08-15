from rest_framework import serializers

from .models import Mark


class MarkSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.user.username",
        read_only=True,
    )

    course_name = serializers.CharField(
        source="course.name",
        read_only=True,
    )

    course_code = serializers.CharField(
        source="course.code",
        read_only=True,
    )

    recorded_by_name = serializers.CharField(
        source="recorded_by.user.username",
        read_only=True,
    )

    percentage = serializers.FloatField(
        read_only=True,
    )

    class Meta:

        model = Mark

        fields = [
            "id",
            "student",
            "student_name",
            "course",
            "course_name",
            "course_code",
            "exam_type",
            "marks_obtained",
            "total_marks",
            "percentage",
            "remarks",
            "recorded_by",
            "recorded_by_name",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "recorded_by",
            "recorded_by_name",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):

        obtained = attrs.get("marks_obtained")
        total = attrs.get("total_marks")

        if (
            obtained is not None
            and total is not None
            and obtained > total
        ):
            raise serializers.ValidationError(
                "marks_obtained cannot be greater than total_marks."
            )

        return attrs
