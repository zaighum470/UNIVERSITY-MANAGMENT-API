from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Course, Enrollment
from .serializers import (
    CourseSerializer,
    EnrollmentSerializer
)
from .permissions import CoursePermission
from students.models import Student
from teachers.models import Teacher
from rest_framework.exceptions import PermissionDenied
from student_api.cache_mixin import CacheMixin


class CourseViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "courses"

    queryset = Course.objects.select_related(
        "teacher",
        "teacher__user"
    ).prefetch_related(
        "enrollments"
    )

    serializer_class = CourseSerializer

    permission_classes = [
        CoursePermission
    ]

    def get_queryset(self):

        user = self.request.user

        # Admins and superusers see every course.
        if user.is_superuser or user.role == "admin":
            return self.queryset

        # Teachers only see (and can act on) the courses assigned to them.
        if user.role == "teacher":

            try:
                teacher = Teacher.objects.get(
                    user=user
                )
            except Teacher.DoesNotExist:
                return Course.objects.none()

            return self.queryset.filter(
                teacher=teacher
            )

        # Students see every course so they can browse and enroll.
        return self.queryset

    def perform_create(self, serializer):

        user = self.request.user

        # A teacher can only create courses they own.
        if user.role == "teacher":

            teacher = Teacher.objects.get(
                user=user
            )

            serializer.save(teacher=teacher)

            return

        serializer.save()

    def perform_update(self, serializer):

        user = self.request.user

        # A teacher must keep ownership of their own course.
        if user.role == "teacher":

            teacher = Teacher.objects.get(
                user=user
            )

            serializer.save(teacher=teacher)

            return

        serializer.save()

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter
    ]

    filterset_fields = [
        "teacher",
        "credits"
    ]

    search_fields = [
        "name",
        "code",
        "description",
        "teacher__user__username"
    ]

    ordering_fields = [
        "name",
        "code",
        "credits",
        "created_at"
    ]

    @action(
    detail=True,
    methods=["post"]
)
    def enroll(self, request, pk=None):

        if request.user.role != "student":
            return Response(
                {
                    "detail": "Only students can enroll."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        course = self.get_object()

        try:
            student = Student.objects.get(
                user=request.user
            )
        except Student.DoesNotExist:
            return Response(
                {
                    "detail": "No student profile found for this user."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if Enrollment.objects.filter(
            student=student,
            course=course,
            is_active=True
        ).exists():

            return Response(
                {
                    "detail": "You are already enrolled."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        enrollment = Enrollment.objects.create(
            student=student,
            course=course
        )

        serializer = EnrollmentSerializer(enrollment)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="my-courses"
    )
    def my_courses(self, request):

        if request.user.role != "student":

            return Response(
                {
                    "detail":
                    "Only students can access this."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        courses = Course.objects.filter(
            enrollments__student__user=request.user,
            enrollments__is_active=True
        ).select_related(
            "teacher",
            "teacher__user"
        ).distinct()

        serializer = self.get_serializer(
            courses,
            many=True
        )

        return Response(
            serializer.data
        )

class EnrollmentViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "enrollments"

    queryset = Enrollment.objects.select_related(
        "student",
        "course",
        "course__teacher",
        "course__teacher__user"
    )

    serializer_class = EnrollmentSerializer

    permission_classes = [
        CoursePermission
    ]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter
    ]

    filterset_fields = [
        "student",
        "course",
        "is_active"
    ]

    search_fields = [
        "student__user__username",
        "course__name",
        "course__code"
    ]

    ordering_fields = [
        "enrolled_at"
    ]

    def get_queryset(self):

        user = self.request.user

        if not user.is_authenticated:
            return Enrollment.objects.none()

        if user.is_superuser or user.role == "admin":
            return self.queryset

        if user.role == "student":
            return self.queryset.filter(
                student__user=user
            )

        if user.role == "teacher":
            return self.queryset.filter(
                course__teacher__user=user
            )

        return Enrollment.objects.none()

    def perform_create(self, serializer):

        user = self.request.user

        if user.role == "teacher":

            course = serializer.validated_data["course"]

            if (
                course.teacher is None
                or course.teacher.user != user
            ):
                raise PermissionDenied(
                    "Teachers can only enroll students "
                    "in their own courses."
                )

        serializer.save()