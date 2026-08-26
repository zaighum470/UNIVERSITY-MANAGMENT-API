# students/views.py

from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q
from .models import Student

from .serializers import (
    StudentSerializer,
    StudentRegistrationSerializer,
    StudentAdminUpdateSerializer,
    StudentSelfUpdateSerializer,
)

from .permissions import (
    StudentPermission,
    StudentRegisterPermission,
)
from .pagination import StudentPagination
from student_api.cache_mixin import CacheMixin

class StudentViewSet(CacheMixin, viewsets.ModelViewSet):
    cache_prefix = "students"

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]
    queryset = Student.objects.select_related(
        "user",
        "teacher",
        "teacher__user"
    )

    serializer_class = StudentSerializer

    permission_classes = [
        StudentPermission,
    ]

    pagination_class = StudentPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "department",
        "semester",
        "teacher",
    ]

    search_fields = [
        "user__username",
        "user__email",
        "department",
        "roll_number",
    ]

    ordering_fields = [
        "cgpa",
        "semester",
        "department",
        "roll_number",
    ]

    # =====================================================
    # SELECT SERIALIZER
    # =====================================================

    def get_serializer_class(self):

        if self.action in [
            "update",
            "partial_update"
        ]:

            if (
                self.request.user.is_superuser
                or self.request.user.role == "admin"
            ):
                return StudentAdminUpdateSerializer

        return StudentSerializer

    # =====================================================
    # CURRENT STUDENT
    # =====================================================

    @action(
        detail=False,
        methods=["get", "patch"],
        url_path="me"
    )
    def me(self, request):

        try:
            student = Student.objects.select_related(
                "user",
                "teacher",
                "teacher__user"
            ).get(
                user=request.user
            )

        except Student.DoesNotExist:

            return Response(
                {
                    "detail": "Student profile does not exist."
                },
                status=404
            )

        # ---------------------------------------------
        # GET /api/students/me/
        # ---------------------------------------------

        if request.method == "GET":

            serializer = StudentSerializer(
                student,
                context={
                    "request": request
                }
            )

            return Response(
                serializer.data
            )

        # ---------------------------------------------
        # PATCH /api/students/me/
        # ---------------------------------------------

        serializer = StudentSelfUpdateSerializer(
            student,
            data=request.data,
            partial=True,
            context={
                "request": request
            }
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data
        )
    @action(detail=False, methods=["get"])
    def top_students(self, request):

        students = Student.objects.filter(
            Q(cgpa__gte=3.5) |
            Q(semester=8)
        )

        serializer = self.get_serializer(
            students,
            many=True
        )

        return Response(serializer.data)


# =========================================================
# STUDENT REGISTRATION
# =========================================================

class StudentRegisterView(
    generics.CreateAPIView
):

    queryset = Student.objects.all()

    serializer_class = (
        StudentRegistrationSerializer
    )

    permission_classes = [
        StudentRegisterPermission
    ]