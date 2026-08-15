from rest_framework import serializers

from .models import Course, Enrollment
from teachers.models import Teacher
from accounts.models import User


class CourseSerializer(serializers.ModelSerializer):

    teacher_name = serializers.CharField(
        source="teacher.user.username",
        read_only=True
    )

    class Meta:

        model = Course

        fields = [
            "id",
            "name",
            "code",
            "description",
            "teacher",
            "teacher_name",
            "credits",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "teacher_name",
        ]

    def validate_name(self, value):

        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "Course name must contain at least 3 characters."
            )

        return value

    def validate_code(self, value):

        value = value.upper()

        if len(value) < 2:
            raise serializers.ValidationError(
                "Course code is too short."
            )

        qs = Course.objects.filter(
            code=value
        )

        if self.instance is not None:
            qs = qs.exclude(
                pk=self.instance.pk
            )

        if qs.exists():
            raise serializers.ValidationError(
                "A course with this code already exists."
            )

        return value

    def validate_credits(self, value):

        if value < 1 or value > 6:
            raise serializers.ValidationError(
                "Credits must be between 1 and 6."
            )

        return value

    def validate_teacher(self, value):

        if value is None:
            return value

        if value.user.role != "teacher":
            raise serializers.ValidationError(
                "Selected user is not a teacher."
            )

        return value


class EnrollmentSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.user.username",
        read_only=True
    )

    student_semester = serializers.IntegerField(
        source="student.semester",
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

    class Meta:

        model = Enrollment

        fields = [
            "id",
            "student",
            "student_name",
            "student_semester",
            "course",
            "course_name",
            "course_code",
            "enrolled_at",
            "is_active",
        ]

        read_only_fields = [
            "id",
            "student_name",
            "student_semester",
            "course_name",
            "course_code",
            "enrolled_at",
        ]

    def validate_student(self, value):

        if value.user.role != "student":
            raise serializers.ValidationError(
                "Selected user is not a student."
            )

        return value

    def validate(self, attrs):

        student = attrs.get("student")
        course = attrs.get("course")

        if student is None or course is None:
            return attrs

        if Enrollment.objects.filter(
            student=student,
            course=course,
            is_active=True
        ).exists():

            raise serializers.ValidationError(
                "Student is already enrolled in this course."
            )

        return attrs