import pytest

from django.contrib.auth import get_user_model
from django.core.cache import cache

from rest_framework.test import APIClient

from students.models import Student
from teachers.models import Teacher
from courses.models import Course, Enrollment


User = get_user_model()


@pytest.fixture(autouse=True)
def _locmem_email_backend(settings):
    """Never attempt real SMTP connections during tests."""
    settings.EMAIL_BACKEND = (
        "django.core.mail.backends.locmem.EmailBackend"
    )


@pytest.fixture(autouse=True)
def _clear_cache():
    """Clear cache before each test to avoid cross-test contamination."""
    cache.clear()


def make_student(username, email, phone, roll, department, semester, cgpa):
    user = User.objects.create_user(
        username=username,
        email=email,
        password="StudentPass123",
        role="student",
        phone=phone,
    )
    Student.objects.create(
        user=user,
        roll_number=roll,
        department=department,
        semester=semester,
        cgpa=cgpa,
    )
    return user


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        username="adminx",
        email="adminx@example.com",
        password="AdminPass123",
    )


@pytest.fixture
def teacher_user(db):
    user = User.objects.create_user(
        username="teacherx",
        email="teacherx@example.com",
        password="TeacherPass123",
        role="teacher",
        phone="03001112223",
    )
    Teacher.objects.create(
        user=user,
        subject="Mathematics",
        salary=50000,
        experience=5,
    )
    return user


@pytest.fixture
def teacher_profile(teacher_user):
    return Teacher.objects.get(user=teacher_user)


@pytest.fixture
def student_user(db):
    return make_student(
        "studentx",
        "studentx@example.com",
        "03001112224",
        "S-001",
        "Computer Science",
        5,
        3.25,
    )


@pytest.fixture
def student_profile(student_user):
    return Student.objects.get(user=student_user)


@pytest.fixture
def other_student(db):
    return make_student(
        "student2",
        "student2@example.com",
        "03001112225",
        "S-002",
        "Mathematics",
        1,
        2.75,
    )


@pytest.fixture
def course(db, teacher_profile):
    return Course.objects.create(
        name="Algebra",
        code="MATH101",
        credits=3,
        teacher=teacher_profile,
    )


@pytest.fixture
def other_course(db):
    fuser = User.objects.create_user(
        username="teacher2x",
        email="teacher2x@example.com",
        password="TeacherPass123",
        role="teacher",
        phone="03001112290",
    )
    fteacher = Teacher.objects.create(
        user=fuser,
        subject="Chemistry",
        salary=55000,
        experience=3,
    )
    return Course.objects.create(
        name="Calculus",
        code="CALC201",
        credits=3,
        teacher=fteacher,
    )


@pytest.fixture
def enrollment(db, course, student_profile):
    return Enrollment.objects.create(
        student=student_profile,
        course=course,
    )


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def client_for(api_client):
    """Return a function that yields an authenticated APIClient for a user."""

    def _make(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client

    return _make


@pytest.fixture
def admin_client(client_for, admin_user):
    return client_for(admin_user)


@pytest.fixture
def teacher_client(client_for, teacher_user):
    return client_for(teacher_user)


@pytest.fixture
def student_client(client_for, student_user):
    return client_for(student_user)
