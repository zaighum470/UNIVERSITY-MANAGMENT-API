from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

from django_filters.rest_framework import (
    DjangoFilterBackend
)

from rest_framework.filters import (
    SearchFilter,
    OrderingFilter
)

from .models import Attendance
from .serializers import AttendanceSerializer
from .permissions import AttendancePermission
from students.models import Student
from teachers.models import Teacher
from courses.models import Course
from student_api.cache_mixin import CacheMixin


class AttendanceViewSet(
    CacheMixin, viewsets.ModelViewSet
):
    cache_prefix = "attendance"

    queryset = Attendance.objects.select_related(
        "student",
        "student__user",
        "course",
        "course__teacher",
        "course__teacher__user",
        "marked_by",
        "marked_by__user"
    )

    serializer_class = AttendanceSerializer

    permission_classes = [
        AttendancePermission
    ]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter
    ]

    filterset_fields = [
        "student",
        "course",
        "date",
        "status",
        "marked_by"
    ]

    search_fields = [
        "student__user__username",
        "course__name",
        "course__code"
    ]

    ordering_fields = [
        "date",
        "created_at"
    ]

    def get_queryset(self):

        user = self.request.user

        # Superuser
        if user.is_superuser:
            return self.queryset

        # Admin
        if user.role == "admin":
            return self.queryset

        # Student
        if user.role == "student":

            return self.queryset.filter(
                student__user=user
            )

        # Teacher
        if user.role == "teacher":

            return self.queryset.filter(
                course__teacher__user=user
            )

        return Attendance.objects.none()

    def perform_create(self, serializer):

        user = self.request.user

        # Admin
        if user.is_superuser or user.role == "admin":

            serializer.save()

            return

        # Teacher
        if user.role == "teacher":

            teacher = Teacher.objects.get(
                user=user
            )

            course = serializer.validated_data[
                "course"
            ]

            # Teacher can only mark
            # attendance for own course

            if course.teacher != teacher:

                from rest_framework.exceptions import (
                    PermissionDenied
                )

                raise PermissionDenied(
                    "You can only mark attendance for your own courses."
                )

            serializer.save(
                marked_by=teacher
            )

            return

    @action(
        detail=False,
        methods=["get"],
        url_path="my-attendance"
    )
    def my_attendance(self, request):

        if request.user.role != "student":

            return Response(
                {
                    "detail":
                    "Only students can access this endpoint."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        records = self.get_queryset()

        serializer = self.get_serializer(
            records,
            many=True
        )

        return Response(
            serializer.data
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="my-percentage"
    )
    def my_percentage(self, request):

        if request.user.role != "student":

            return Response(
                {
                    "detail":
                    "Only students can access this endpoint."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        records = self.get_queryset()

        total = records.count()

        if total == 0:

            return Response({
                "total_classes": 0,
                "present": 0,
                "absent": 0,
                "late": 0,
                "attendance_percentage": 0
            })

        present = records.filter(
            status="present"
        ).count()

        late = records.filter(
            status="late"
        ).count()

        absent = records.filter(
            status="absent"
        ).count()

        percentage = (
            (present + late) / total
        ) * 100

        return Response({

            "total_classes": total,

            "present": present,

            "absent": absent,

            "late": late,

            "attendance_percentage":
                round(
                    percentage,
                    2
                )
        })

    @action(
        detail=False,
        methods=["post"],
        url_path="bulk-mark"
    )
    def bulk_mark(self, request):

        if (
            not request.user.is_superuser
            and request.user.role not in [
                "admin",
                "teacher",
            ]
        ):

            return Response(
                {
                    "detail":
                    "Only admins or teachers can bulk-mark attendance."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        course_id = request.data.get("course")
        date = request.data.get("date")
        records = request.data.get("records")

        if not course_id or not date or not isinstance(records, list):

            return Response(
                {
                    "detail":
                    "course, date and records (list) are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            course = Course.objects.get(
                id=course_id
            )
        except Course.DoesNotExist:

            return Response(
                {"detail": "Course not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if request.user.role == "teacher":

            teacher = Teacher.objects.get(
                user=request.user
            )

            if course.teacher != teacher:

                return Response(
                    {
                        "detail":
                        "You can only mark attendance for your own courses."
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

        created_ids = []
        errors = []

        with transaction.atomic():

            for entry in records:

                student_id = entry.get("student")
                entry_status = entry.get("status")
                remarks = entry.get("remarks", "")

                if not student_id or not entry_status:

                    errors.append({
                        "entry": entry,
                        "error":
                        "student and status are required."
                    })
                    continue

                if entry_status not in [
                    "present",
                    "absent",
                    "late",
                ]:

                    errors.append({
                        "entry": entry,
                        "error": "Invalid status."
                    })
                    continue

                try:
                    student = Student.objects.get(
                        id=student_id
                    )
                except Student.DoesNotExist:

                    errors.append({
                        "entry": entry,
                        "error":
                        "Student not found."
                    })
                    continue

                obj, created = Attendance.objects.update_or_create(
                    student=student,
                    course=course,
                    date=date,
                    defaults={
                        "status": entry_status,
                        "remarks": remarks,
                        "marked_by":
                            course.teacher
                            if course.teacher
                            else None,
                    },
                )

                created_ids.append(obj.id)

        return Response(
            {
                "saved_ids": created_ids,
                "errors": errors,
                "saved_count": len(created_ids),
                "error_count": len(errors),
            },
            status=status.HTTP_200_OK
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="by-course"
    )
    def by_course(self, request):

        course_id = request.query_params.get("course")
        date = request.query_params.get("date")

        if not course_id:

            return Response(
                {
                    "detail":
                    "course query parameter is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        qs = self.get_queryset().filter(
            course_id=course_id
        )

        if date:
            qs = qs.filter(date=date)

        serializer = self.get_serializer(
            qs,
            many=True
        )

        return Response(serializer.data)

    @action(
        detail=False,
        methods=["get"],
        url_path="course-stats"
    )
    def course_stats(self, request):

        if (
            not request.user.is_superuser
            and request.user.role not in [
                "admin",
                "teacher",
            ]
        ):

            return Response(
                {
                    "detail":
                    "Only admins or teachers can view course stats."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        qs = self.get_queryset()

        stats = []

        courses = Course.objects.all()

        if request.user.role == "teacher":

            teacher = Teacher.objects.get(
                user=request.user
            )
            courses = courses.filter(
                teacher=teacher
            )

        for course in courses:

            course_records = qs.filter(
                course=course
            )

            total = course_records.count()
            total_classes = course_records.values(
                "date"
            ).distinct().count()

            if total == 0:

                stats.append({
                    "course_id": course.id,
                    "course_code": course.code,
                    "course_name": course.name,
                    "total_classes": 0,
                    "present": 0,
                    "absent": 0,
                    "late": 0,
                    "attendance_percentage": 0,
                })
                continue

            present = course_records.filter(
                status="present"
            ).count()
            late = course_records.filter(
                status="late"
            ).count()
            absent = course_records.filter(
                status="absent"
            ).count()

            percentage = (
                (present + late) / total
            ) * 100

            stats.append({

                "course_id": course.id,
                "course_code": course.code,
                "course_name": course.name,
                "total_classes": total_classes,
                "present": present,
                "absent": absent,
                "late": late,
                "attendance_percentage":
                    round(percentage, 2),
            })

        return Response(stats)

    @action(
        detail=True,
        methods=["get"],
        url_path="student-report"
    )
    def student_report(self, request, pk=None):

        if (
            not request.user.is_superuser
            and request.user.role not in [
                "admin",
                "teacher",
            ]
        ):

            return Response(
                {
                    "detail":
                    "Only admins or teachers can view student reports."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            student = Student.objects.get(
                id=pk
            )
        except Student.DoesNotExist:

            return Response(
                {"detail": "Student not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        records = self.get_queryset().filter(
            student=student
        )

        total = records.count()
        present = records.filter(
            status="present"
        ).count()
        late = records.filter(
            status="late"
        ).count()
        absent = records.filter(
            status="absent"
        ).count()

        percentage = 0
        if total > 0:
            percentage = (
                (present + late) / total
            ) * 100

        per_course = []

        for course in Course.objects.all():

            course_records = records.filter(
                course=course
            )

            c_total = course_records.count()

            if c_total == 0:
                continue

            c_present = course_records.filter(
                status="present"
            ).count()
            c_late = course_records.filter(
                status="late"
            ).count()
            c_absent = course_records.filter(
                status="absent"
            ).count()

            c_percentage = (
                (c_present + c_late) / c_total
            ) * 100

            per_course.append({
                "course_id": course.id,
                "course_code": course.code,
                "course_name": course.name,
                "total_classes": c_total,
                "present": c_present,
                "absent": c_absent,
                "late": c_late,
                "attendance_percentage":
                    round(c_percentage, 2),
            })

        return Response({
            "student_id": student.id,
            "student_username":
                student.user.username,
            "overall": {
                "total_classes": total,
                "present": present,
                "absent": absent,
                "late": late,
                "attendance_percentage":
                    round(percentage, 2),
            },
            "per_course": per_course,
        })