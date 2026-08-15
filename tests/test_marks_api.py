import pytest

from marks.models import Mark


def create_mark(client, student_profile, course, obtained=85, total=100):
    return client.post(
        "/api/marks/",
        {
            "student": student_profile.id,
            "course": course.id,
            "exam_type": "midterm",
            "marks_obtained": obtained,
            "total_marks": total,
            "remarks": "good",
        },
        format="json",
    )


@pytest.mark.django_db
def test_teacher_can_record_mark(teacher_client, course, student_profile):
    r = create_mark(teacher_client, student_profile, course)
    assert r.status_code == 201
    assert r.data["recorded_by_name"] == "teacherx"
    assert r.data["percentage"] == 85.0


@pytest.mark.django_db
def test_teacher_cannot_record_for_foreign_course(teacher_client, student_profile):
    from teachers.models import Teacher
    from courses.models import Course
    from django.contrib.auth import get_user_model

    User = get_user_model()
    fuser = User.objects.create_user(
        username="teacher4x",
        email="teacher4x@example.com",
        password="TeacherPass123",
        role="teacher",
        phone="03001112270",
    )
    fteacher = Teacher.objects.create(
        user=fuser, subject="History", salary=48000, experience=4
    )
    fcourse = Course.objects.create(
        name="History 101", code="HIS101", credits=3, teacher=fteacher
    )
    r = create_mark(teacher_client, student_profile, fcourse)
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_cannot_record_mark(student_client, course, student_profile):
    r = create_mark(student_client, student_profile, course)
    assert r.status_code == 403


@pytest.mark.django_db
def test_marks_cannot_exceed_total(teacher_client, course, student_profile):
    r = create_mark(teacher_client, student_profile, course, obtained=110, total=100)
    assert r.status_code == 400


@pytest.mark.django_db
def test_student_only_sees_own_marks(student_client, course, student_profile, other_student):
    Mark.objects.create(
        student=student_profile,
        course=course,
        exam_type="midterm",
        marks_obtained=80,
        total_marks=100,
    )
    Mark.objects.create(
        student=other_student.student_profile,
        course=course,
        exam_type="midterm",
        marks_obtained=60,
        total_marks=100,
    )
    r = student_client.get("/api/marks/")
    assert r.status_code == 200
    for item in r.data["results"]:
        assert item["student_name"] == "studentx"


@pytest.mark.django_db
def test_teacher_only_sees_own_course_marks(
    teacher_client,
    course,
    student_profile,
):
    Mark.objects.create(
        student=student_profile,
        course=course,
        exam_type="final",
        marks_obtained=90,
        total_marks=100,
    )
    r = teacher_client.get("/api/marks/")
    assert r.status_code == 200
    assert r.data["count"] == 1


@pytest.mark.django_db
def test_student_my_marks(student_client, course, student_profile):
    Mark.objects.create(
        student=student_profile,
        course=course,
        exam_type="quiz",
        marks_obtained=15,
        total_marks=20,
    )
    r = student_client.get("/api/marks/my-marks/")
    assert r.status_code == 200
    assert len(r.data) == 1


@pytest.mark.django_db
def test_teacher_cannot_use_my_marks(teacher_client):
    r = teacher_client.get("/api/marks/my-marks/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_course_summary_teacher(teacher_client, course, student_profile):
    Mark.objects.create(
        student=student_profile,
        course=course,
        exam_type="midterm",
        marks_obtained=80,
        total_marks=100,
    )
    r = teacher_client.get("/api/marks/course-summary/")
    assert r.status_code == 200
    assert any(s["course_code"] == "MATH101" for s in r.data)
