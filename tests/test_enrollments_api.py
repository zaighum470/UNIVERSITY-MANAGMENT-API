import pytest

from courses.models import Enrollment
from students.models import Student
from django.contrib.auth import get_user_model


User = get_user_model()


def make_student(username, phone, roll):
    user = User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="StudentPass123",
        role="student",
        phone=phone,
    )
    return Student.objects.create(
        user=user,
        roll_number=roll,
        department="Physics",
        semester=2,
        cgpa=2.80,
    )


@pytest.mark.django_db
def test_admin_lists_all_enrollments(admin_client, enrollment, course, other_course):
    s = make_student("extra1", "03001112240", "S-300")
    Enrollment.objects.create(student=s, course=other_course)
    r = admin_client.get("/api/enrollments/")
    assert r.status_code == 200
    assert r.data["count"] == 2


@pytest.mark.django_db
def test_student_only_sees_own_enrollments(student_client, enrollment, course, other_student):
    Enrollment.objects.create(
        student=Student.objects.get(user=other_student),
        course=course,
    )
    r = student_client.get("/api/enrollments/")
    assert r.status_code == 200
    for item in r.data["results"]:
        assert item["student_name"] == "studentx"


@pytest.mark.django_db
def test_teacher_only_sees_own_course_enrollments(
    teacher_client,
    enrollment,
    course,
    teacher_profile,
):
    s = make_student("extra1", "03001112240", "S-300")
    Enrollment.objects.create(student=s, course=course)
    r = teacher_client.get("/api/enrollments/")
    assert r.status_code == 200
    assert r.data["count"] == 2


@pytest.mark.django_db
def test_enrollment_serializer_exposes_semester(
    teacher_client,
    enrollment,
    student_user,
):
    r = teacher_client.get(f"/api/enrollments/?course={enrollment.course.id}&page_size=200")
    assert r.status_code == 200
    assert r.data["count"] == 1
    assert r.data["results"][0]["student_semester"] == 5


@pytest.mark.django_db
def test_teacher_can_create_enrollment_in_own_course(
    teacher_client,
    course,
    other_student,
    teacher_profile,
):
    r = teacher_client.post(
        "/api/enrollments/",
        {
            "student": Student.objects.get(user=other_student).id,
            "course": course.id,
        },
        format="json",
    )
    assert r.status_code == 201


@pytest.mark.django_db
def test_teacher_cannot_enroll_into_foreign_course(
    teacher_client,
    other_student,
):
    from teachers.models import Teacher
    from courses.models import Course

    foreign_user = User.objects.create_user(
        username="teacher2x",
        email="teacher2x@example.com",
        password="TeacherPass123",
        role="teacher",
        phone="03001112250",
    )
    foreign_teacher = Teacher.objects.create(
        user=foreign_user,
        subject="Chemistry",
        salary=55000,
        experience=3,
    )
    foreign_course = Course.objects.create(
        name="Chemistry 101",
        code="CHEM101",
        credits=3,
        teacher=foreign_teacher,
    )
    r = teacher_client.post(
        "/api/enrollments/",
        {
            "student": Student.objects.get(user=other_student).id,
            "course": foreign_course.id,
        },
        format="json",
    )
    assert r.status_code == 403
