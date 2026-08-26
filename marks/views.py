from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied

from django.db.models import Avg, Count
from django.db.models.functions import Coalesce

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter,
)

from .models import Mark
from .serializers import MarkSerializer
from .permissions import MarkPermission
from students.models import Student
from teachers.models import Teacher
from courses.models import Course
from student_api.cache_mixin import CacheMixin


class MarkViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "marks"

    queryset = Mark.objects.select_related(
        "student",
        "student__user",
        "course",
        "course__teacher",
        "course__teacher__user",
        "recorded_by",
        "recorded_by__user",
    )

    serializer_class = MarkSerializer

    permission_classes = [
        MarkPermission,
    ]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "student",
        "course",
        "exam_type",
        "recorded_by",
    ]

    search_fields = [
        "student__user__username",
        "course__name",
        "course__code",
        "exam_type",
    ]

    ordering_fields = [
        "marks_obtained",
        "created_at",
    ]

    def get_queryset(self):

        user = self.request.user

        if user.is_superuser or user.role == "admin":
            return self.queryset

        if user.role == "student":
            return self.queryset.filter(
                student__user=user,
            )

        if user.role == "teacher":
            return self.queryset.filter(
                course__teacher__user=user,
            )

        return Mark.objects.none()

    def perform_create(self, serializer):

        user = self.request.user

        if user.is_superuser or user.role == "admin":
            serializer.save()
            return

        if user.role == "teacher":

            teacher = Teacher.objects.get(
                user=user,
            )

            course = serializer.validated_data["course"]

            if course.teacher != teacher:
                raise PermissionDenied(
                    "You can only record marks for your own courses."
                )

            serializer.save(
                recorded_by=teacher,
            )
            return

    @action(
        detail=False,
        methods=["get"],
        url_path="my-marks",
    )
    def my_marks(self, request):

        if request.user.role != "student":
            return Response(
                {"detail": "Only students can access this endpoint."},
                status=status.HTTP_403_FORBIDDEN,
            )

        records = self.get_queryset()

        serializer = self.get_serializer(
            records,
            many=True,
        )

        return Response(serializer.data)

    @action(
        detail=False,
        methods=["get"],
        url_path="course-summary",
    )
    def course_summary(self, request):

        user = request.user

        if user.role not in [
            "admin",
            "teacher",
        ] and not user.is_superuser:
            return Response(
                {
                    "detail":
                    "Only admins or teachers can view course summary.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        qs = self.get_queryset()

        course_id = request.query_params.get("course")

        if course_id:
            qs = qs.filter(course_id=course_id)

        summary = (
            qs.values(
                "course__id",
                "course__code",
                "course__name",
                "exam_type",
            )
            .annotate(
                avg_marks=Avg("marks_obtained"),
                avg_total=Avg("total_marks"),
                student_count=Count("id", distinct=True),
            )
        )

        result = []

        for row in summary:

            total = row["avg_total"] or 0
            avg = row["avg_marks"] or 0
            percentage = (
                round((avg / total) * 100, 2) if total else 0
            )

            result.append({
                "course_id": row["course__id"],
                "course_code": row["course__code"],
                "course_name": row["course__name"],
                "exam_type": row["exam_type"],
                "student_count": row["student_count"],
                "average_marks": round(avg, 2),
                "average_total": round(total, 2),
                "average_percentage": percentage,
            })

        return Response(result)
