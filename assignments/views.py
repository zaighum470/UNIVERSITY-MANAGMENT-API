from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied

from django.utils import timezone
from django.db.models import Count

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import (
    SearchFilter,
    OrderingFilter,
)

from .models import Assignment, Submission
from .serializers import (
    AssignmentSerializer,
    SubmissionSerializer,
)
from .permissions import (
    AssignmentPermission,
    SubmissionPermission,
)

from students.models import Student
from teachers.models import Teacher
from student_api.cache_mixin import CacheMixin


class AssignmentViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "assignments"

    queryset = Assignment.objects.select_related(
        "course",
        "course__teacher",
        "course__teacher__user",
        "created_by",
        "created_by__user",
    )

    serializer_class = AssignmentSerializer

    permission_classes = [
        AssignmentPermission,
    ]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "course",
        "created_by",
    ]

    search_fields = [
        "title",
        "description",
        "course__name",
        "course__code",
    ]

    ordering_fields = [
        "due_date",
        "created_at",
    ]

    def get_queryset(self):

        user = self.request.user

        if user.is_superuser or user.role == "admin":
            return self.queryset

        if user.role == "teacher":
            return self.queryset.filter(
                course__teacher__user=user,
            )

        if user.role == "student":

            enrolled_course_ids = Student.objects.filter(
                user=user,
                enrollments__is_active=True,
            ).values_list(
                "enrollments__course_id",
                flat=True,
            ).distinct()

            return self.queryset.filter(
                course_id__in=enrolled_course_ids,
            )

        return Assignment.objects.none()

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
                    "You can only create assignments for your own courses."
                )

            serializer.save(
                created_by=teacher,
            )

    @action(
        detail=False,
        methods=["get"],
        url_path="upcoming",
    )
    def upcoming(self, request):

        qs = self.get_queryset().filter(
            due_date__gt=timezone.now(),
        )

        serializer = self.get_serializer(
            qs,
            many=True,
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["get"],
        url_path="submissions",
    )
    def list_submissions(self, request, pk=None):

        assignment = self.get_object()

        if (
            request.user.role != "admin"
            and not request.user.is_superuser
        ):

            if request.user.role == "teacher":

                teacher = Teacher.objects.get(
                    user=request.user,
                )

                if assignment.course.teacher != teacher:
                    raise PermissionDenied(
                        "You can only view submissions for your own courses."
                    )

            else:
                return Response(
                    {
                        "detail":
                        "Only admins/teachers can view all submissions.",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        submissions = assignment.submissions.select_related(
            "student",
            "student__user",
            "graded_by",
            "graded_by__user",
        )

        serializer = SubmissionSerializer(
            submissions,
            many=True,
        )

        return Response(serializer.data)


class SubmissionViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "submissions"

    queryset = Submission.objects.select_related(
        "assignment",
        "assignment__course",
        "student",
        "student__user",
        "graded_by",
        "graded_by__user",
    )

    serializer_class = SubmissionSerializer

    permission_classes = [
        SubmissionPermission,
    ]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "assignment",
        "student",
        "status",
    ]

    search_fields = [
        "assignment__title",
        "student__user__username",
    ]

    ordering_fields = [
        "submitted_at",
        "marks_awarded",
    ]

    def get_queryset(self):

        user = self.request.user

        if user.is_superuser or user.role == "admin":
            return self.queryset

        if user.role == "teacher":
            return self.queryset.filter(
                assignment__course__teacher__user=user,
            )

        if user.role == "student":
            return self.queryset.filter(
                student__user=user,
            )

        return Submission.objects.none()

    def perform_create(self, serializer):

        user = self.request.user

        if user.role != "student":
            raise PermissionDenied(
                "Only students can submit assignments."
            )

        student = Student.objects.get(
            user=user,
        )

        assignment = serializer.validated_data["assignment"]

        if Submission.objects.filter(
            assignment=assignment,
            student=student,
        ).exists():
            from rest_framework.exceptions import ValidationError

            raise ValidationError(
                "You have already submitted this assignment."
            )

        is_late = timezone.now() > assignment.due_date

        serializer.save(
            student=student,
            status="late" if is_late else "submitted",
        )

    def perform_update(self, serializer):

        user = self.request.user

        if user.role not in [
            "admin",
            "teacher",
        ] and not user.is_superuser:
            raise PermissionDenied(
                "Only admins/teachers can grade submissions."
            )

        if user.role == "teacher":

            teacher = Teacher.objects.get(
                user=user,
            )

            submission = self.get_object()

            if (
                submission.assignment.course.teacher
                != teacher
            ):
                raise PermissionDenied(
                    "You can only grade submissions for your own courses."
                )

            serializer.save(
                graded_by=teacher,
                graded_at=timezone.now(),
                status="graded",
            )
            return

        serializer.save(
            graded_at=timezone.now(),
            status="graded",
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="my-submissions",
    )
    def my_submissions(self, request):

        if request.user.role != "student":
            return Response(
                {
                    "detail":
                    "Only students can access this endpoint.",
                },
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
        url_path="stats",
    )
    def stats(self, request):

        user = request.user

        if (
            user.role not in [
                "admin",
                "teacher",
            ]
            and not user.is_superuser
        ):
            return Response(
                {
                    "detail":
                    "Only admins/teachers can view stats.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        qs = self.get_queryset()

        counts = qs.values("status").annotate(
            total=Count("id"),
        )

        return Response(list(counts))
