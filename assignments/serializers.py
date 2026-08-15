from rest_framework import serializers

from .models import Assignment, Submission


class AssignmentSerializer(serializers.ModelSerializer):

    course_name = serializers.CharField(
        source="course.name",
        read_only=True,
    )

    course_code = serializers.CharField(
        source="course.code",
        read_only=True,
    )

    created_by_name = serializers.CharField(
        source="created_by.user.username",
        read_only=True,
    )

    is_overdue = serializers.BooleanField(
        read_only=True,
    )

    class Meta:

        model = Assignment

        fields = [
            "id",
            "title",
            "description",
            "course",
            "course_name",
            "course_code",
            "created_by",
            "created_by_name",
            "due_date",
            "total_marks",
            "attachment",
            "is_overdue",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_by",
            "created_by_name",
            "created_at",
            "updated_at",
        ]


class SubmissionSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.user.username",
        read_only=True,
    )

    assignment_title = serializers.CharField(
        source="assignment.title",
        read_only=True,
    )

    graded_by_name = serializers.CharField(
        source="graded_by.user.username",
        read_only=True,
    )

    class Meta:

        model = Submission

        fields = [
            "id",
            "assignment",
            "assignment_title",
            "student",
            "student_name",
            "submission_text",
            "attachment",
            "submitted_at",
            "status",
            "marks_awarded",
            "feedback",
            "graded_by",
            "graded_by_name",
            "graded_at",
        ]

        read_only_fields = [
            "id",
            "student",
            "student_name",
            "assignment_title",
            "submitted_at",
            "graded_by",
            "graded_by_name",
            "graded_at",
        ]

    def validate(self, attrs):

        marks = attrs.get("marks_awarded")
        assignment = attrs.get("assignment") or getattr(
            self.instance,
            "assignment",
            None,
        )

        if (
            marks is not None
            and assignment is not None
            and marks > assignment.total_marks
        ):
            raise serializers.ValidationError(
                "marks_awarded cannot exceed assignment total_marks."
            )

        return attrs
