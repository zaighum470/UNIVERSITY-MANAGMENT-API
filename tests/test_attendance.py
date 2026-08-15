import pytest

from django.contrib.auth import get_user_model

from rest_framework.test import APIClient


User = get_user_model()


@pytest.mark.django_db
def test_student_cannot_create_attendance():

    user = User.objects.create_user(
        username="student_test",
        password="TestPassword123",
        role="student"
    )

    client = APIClient()

    client.force_authenticate(
        user=user
    )

    response = client.post(
        "/api/attendance/",
        {},
        format="json"
    )

    assert response.status_code == 403
@pytest.mark.django_db
def test_student_can_view_attendance():

    user = User.objects.create_user(
        username="student_view",
        password="TestPassword123",
        role="student"
    )

    client = APIClient()

    client.force_authenticate(
        user=user
    )

    response = client.get(
        "/api/attendance/"
    )

    assert response.status_code == 200
@pytest.mark.django_db
def test_admin_can_view_attendance():

    user = User.objects.create_superuser(
        username="admin_test",
        email="admin@test.com",
        password="AdminPassword123"
    )

    client = APIClient()

    client.force_authenticate(
        user=user
    )

    response = client.get(
        "/api/attendance/"
    )

    assert response.status_code == 200