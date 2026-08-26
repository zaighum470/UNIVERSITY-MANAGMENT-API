from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Teacher
from django.db.models import Count
from students.models import Student
from .serializers import (
    TeacherSerializer,
    TeacherRegistrationSerializer,
    TeacherAdminUpdateSerializer,
    TeacherSelfUpdateSerializer,
)
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .permissions import TeacherPermission, TeacherRegisterPermission
from students.serializers import StudentSerializer
from .pagination import TeacherPagination
from student_api.cache_mixin import CacheMixin


class TeacherViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "teachers"

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]
    queryset = Teacher.objects.select_related(
        "user"
    ).prefetch_related(
        "students"
    )

    serializer_class = TeacherSerializer

    permission_classes = [TeacherPermission]

    pagination_class = TeacherPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "subject",
        "experience",
    ]

    search_fields = [
        "user__username",
        "subject",
    ]

    ordering_fields = [
        "salary",
        "experience",
        "subject",
    ]

    def get_serializer_class(self):

        if self.action in ["update", "partial_update"]:

            if (
                self.request.user.is_superuser
                or self.request.user.role == "admin"
            ):
                return TeacherAdminUpdateSerializer

        return TeacherSerializer

    @action(
    detail=False,
    methods=["get", "patch"],
    url_path="me"
)
    def me(self, request):

        try:
            teacher = Teacher.objects.select_related(
                "user"
            ).get(
                user=request.user
            )

        except Teacher.DoesNotExist:

            return Response(
                {"detail": "Teacher profile does not exist."},
                status=404
            )

        if request.method == "GET":

            serializer = TeacherSerializer(
                teacher,
                context={"request": request}
            )

            return Response(serializer.data)

        serializer = TeacherSelfUpdateSerializer(
            teacher,
            data=request.data,
            partial=True,
            context={"request": request}
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            TeacherSerializer(
                teacher,
                context={"request": request}
            ).data
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="my-students"
    )
    def my_students(self, request):

        try:
            teacher = Teacher.objects.get(
                user=request.user
            )
        except Teacher.DoesNotExist:
            return Response(
                [],
                status=status.HTTP_200_OK
            )

        students = Student.objects.filter(
            enrollments__course__teacher=teacher,
            enrollments__is_active=True
        ).select_related(
            "user"
        ).distinct()

        serializer = StudentSerializer(
            students,
            many=True
        )

        return Response(
            serializer.data
        )

    @action(detail=False, methods=["get"])
    def statistics(self, request):

        teachers = Teacher.objects.annotate(
            student_count=Count(
                "courses__enrollments__student",
                distinct=True
            )
        )

        data = []

        for teacher in teachers:

            data.append({
                "id": teacher.id,
                "username": teacher.user.username,
                "subject": teacher.subject,
                "student_count": teacher.student_count
            })

        return Response(data)
class TeacherRegisterView(
    generics.CreateAPIView
):

    queryset = Teacher.objects.all()

    serializer_class = TeacherRegistrationSerializer

    permission_classes = [TeacherRegisterPermission]