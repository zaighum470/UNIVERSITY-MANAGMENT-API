import pytest

from django.contrib.auth import get_user_model

from students.models import Student
from teachers.models import Teacher


User = get_user_model()

STUDENT_PAYLOAD = {
    "username": "newstudent",
    "email": "newstudent@example.com",
    "password": "StudentPass123",
    "phone": "03001112230",
    "roll_number": "S-100",
    "department": "Physics",
    "semester": 3,
    "cgpa": 3.00,
}

TEACHER_PAYLOAD = {
    "username": "newteacher",
    "email": "newteacher@example.com",
    "password": "TeacherPass123",
    "phone": "03001112231",
    "subject": "Physics",
    "salary": 60000,
    "experience": 8,
}


@pytest.mark.django_db
def test_account_register_public(api_client):
    r = api_client.post(
        "/api/accounts/register/",
        {**STUDENT_PAYLOAD, "role": "student"},
        format="json",
    )
    assert r.status_code == 201
    assert User.objects.filter(username="newstudent").exists()


@pytest.mark.django_db
def test_student_register_requires_auth(api_client):
    r = api_client.post("/api/students/register/", STUDENT_PAYLOAD, format="json")
    assert r.status_code == 401


@pytest.mark.django_db
def test_admin_can_register_student(admin_client):
    r = admin_client.post("/api/students/register/", STUDENT_PAYLOAD, format="json")
    assert r.status_code == 201
    user = User.objects.get(username="newstudent")
    assert user.role == "student"
    assert Student.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_teacher_can_register_student(teacher_client):
    r = teacher_client.post("/api/students/register/", STUDENT_PAYLOAD, format="json")
    assert r.status_code == 201


@pytest.mark.django_db
def test_student_register_duplicate_username(admin_client, student_user):
    r = admin_client.post(
        "/api/students/register/",
        {**STUDENT_PAYLOAD, "username": student_user.username},
        format="json",
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_student_register_invalid_phone(admin_client):
    r = admin_client.post(
        "/api/students/register/",
        {**STUDENT_PAYLOAD, "phone": "123"},
        format="json",
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_student_register_semester7_needs_cgpa_2(admin_client):
    r = admin_client.post(
        "/api/students/register/",
        {**STUDENT_PAYLOAD, "semester": 7, "cgpa": 1.50},
        format="json",
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_teacher_register_admin_only(api_client, admin_client):
    r = api_client.post("/api/teachers/register/", TEACHER_PAYLOAD, format="json")
    assert r.status_code == 401

    r = admin_client.post("/api/teachers/register/", TEACHER_PAYLOAD, format="json")
    assert r.status_code == 201
    user = User.objects.get(username="newteacher")
    assert user.role == "teacher"
    assert Teacher.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_teacher_register_denied_for_student(student_client):
    r = student_client.post("/api/teachers/register/", TEACHER_PAYLOAD, format="json")
    assert r.status_code == 403


@pytest.mark.django_db
def test_login_returns_tokens(api_client, student_user):
    r = api_client.post(
        "/api/token/",
        {"username": "studentx", "password": "StudentPass123"},
        format="json",
    )
    assert r.status_code == 200
    assert "access" in r.data
    assert "refresh" in r.data


@pytest.mark.django_db
def test_login_wrong_password(api_client, student_user):
    r = api_client.post(
        "/api/token/",
        {"username": "studentx", "password": "wrong-password"},
        format="json",
    )
    assert r.status_code == 401


@pytest.mark.django_db
def test_refresh_token(api_client, student_user):
    login = api_client.post(
        "/api/token/",
        {"username": "studentx", "password": "StudentPass123"},
        format="json",
    )
    r = api_client.post(
        "/api/token/refresh/",
        {"refresh": login.data["refresh"]},
        format="json",
    )
    assert r.status_code == 200
    assert "access" in r.data
