import pytest

from datetime import date

from attendance.models import Attendance


def mark_attendance(client, course, student_profile, d, status="present"):
    return client.post(
        "/api/attendance/",
        {
            "student": student_profile.id,
            "course": course.id,
            "date": d,
            "status": status,
            "remarks": "on time",
        },
        format="json",
    )


@pytest.mark.django_db
def test_teacher_can_mark_attendance(teacher_client, course, student_profile):
    r = mark_attendance(teacher_client, course, student_profile, "2026-08-10")
    assert r.status_code == 201
    assert r.data["marked_by_name"] == "teacherx"


@pytest.mark.django_db
def test_teacher_cannot_mark_foreign_course(teacher_client, student_profile):
    from teachers.models import Teacher
    from courses.models import Course
    from django.contrib.auth import get_user_model

    User = get_user_model()
    fuser = User.objects.create_user(
        username="teacher3x",
        email="teacher3x@example.com",
        password="TeacherPass123",
        role="teacher",
        phone="03001112260",
    )
    fteacher = Teacher.objects.create(
        user=fuser, subject="Biology", salary=52000, experience=2
    )
    fcourse = Course.objects.create(
        name="Biology 101", code="BIO101", credits=3, teacher=fteacher
    )
    r = mark_attendance(teacher_client, fcourse, student_profile, "2026-08-10")
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_cannot_create_attendance(student_client, course, student_profile):
    r = mark_attendance(student_client, course, student_profile, "2026-08-10")
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_can_view_own_attendance(student_client, enrollment):
    Attendance.objects.create(
        student=enrollment.student,
        course=enrollment.course,
        date=date(2026, 8, 10),
        status="present",
    )
    r = student_client.get("/api/attendance/")
    assert r.status_code == 200
    assert r.data["count"] == 1


@pytest.mark.django_db
def test_duplicate_attendance_rejected(teacher_client, course, student_profile):
    mark_attendance(teacher_client, course, student_profile, "2026-08-10")
    r = mark_attendance(teacher_client, course, student_profile, "2026-08-10")
    assert r.status_code == 400


@pytest.mark.django_db
def test_teacher_bulk_mark(teacher_client, course, student_profile, other_student):
    from students.models import Student

    records = [
        {"student": student_profile.id, "status": "present"},
        {"student": Student.objects.get(user=other_student).id, "status": "absent"},
    ]
    r = teacher_client.post(
        "/api/attendance/bulk-mark/",
        {"course": course.id, "date": "2026-08-11", "records": records},
        format="json",
    )
    assert r.status_code == 200
    assert r.data["saved_count"] == 2
    assert r.data["error_count"] == 0


@pytest.mark.django_db
def test_bulk_mark_requires_fields(teacher_client, course):
    r = teacher_client.post(
        "/api/attendance/bulk-mark/",
        {"course": course.id},
        format="json",
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_student_my_attendance(student_client, enrollment):
    Attendance.objects.create(
        student=enrollment.student,
        course=enrollment.course,
        date=date(2026, 8, 10),
        status="present",
    )
    r = student_client.get("/api/attendance/my-attendance/")
    assert r.status_code == 200
    assert len(r.data) == 1


@pytest.mark.django_db
def test_teacher_cannot_use_my_attendance(teacher_client):
    r = teacher_client.get("/api/attendance/my-attendance/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_my_percentage(student_client, enrollment):
    for d in ["2026-08-10", "2026-08-11"]:
        Attendance.objects.create(
            student=enrollment.student,
            course=enrollment.course,
            date=d,
            status="present",
        )
    Attendance.objects.create(
        student=enrollment.student,
        course=enrollment.course,
        date="2026-08-12",
        status="absent",
    )
    r = student_client.get("/api/attendance/my-percentage/")
    assert r.status_code == 200
    assert r.data["attendance_percentage"] == 66.67


@pytest.mark.django_db
def test_course_stats_counts_classes_by_date(teacher_client, course, student_profile, other_student):
    from students.models import Student

    records = [
        {"student": student_profile.id, "status": "present"},
        {"student": Student.objects.get(user=other_student).id, "status": "present"},
    ]
    for d in ["2026-08-10", "2026-08-11"]:
        teacher_client.post(
            "/api/attendance/bulk-mark/",
            {"course": course.id, "date": d, "records": records},
            format="json",
        )
    r = teacher_client.get("/api/attendance/course-stats/")
    assert r.status_code == 200
    stats = [s for s in r.data if s["course_code"] == "MATH101"][0]
    assert stats["total_classes"] == 2
    assert stats["present"] == 4


@pytest.mark.django_db
def test_by_course_requires_course(teacher_client):
    r = teacher_client.get("/api/attendance/by-course/")
    assert r.status_code == 400


@pytest.mark.django_db
def test_by_course_filters_by_date(teacher_client, course, student_profile):
    Attendance.objects.create(
        student=student_profile,
        course=course,
        date=date(2026, 8, 10),
        status="present",
    )
    Attendance.objects.create(
        student=student_profile,
        course=course,
        date=date(2026, 8, 11),
        status="late",
    )
    r = teacher_client.get(f"/api/attendance/by-course/?course={course.id}&date=2026-08-10")
    assert r.status_code == 200
    assert len(r.data) == 1
    assert r.data[0]["status"] == "present"


@pytest.mark.django_db
def test_student_cannot_view_course_stats(student_client):
    r = student_client.get("/api/attendance/course-stats/")
    assert r.status_code == 403
