import pytest

from django.contrib.auth import get_user_model

from rest_framework.test import APIClient


User = get_user_model()


@pytest.mark.django_db
def test_user_can_login():

    User.objects.create_user(
        username="testlogin",
        email="testlogin@example.com",
        password="TestPassword123",
        role="student"
    )

    client = APIClient()

    response = client.post(
        "/api/token/",
        {
            "username": "testlogin",
            "password": "TestPassword123"
        },
        format="json"
    )

    assert response.status_code == 200

    assert "access" in response.data

    assert "refresh" in response.data