import pytest

from django.contrib.auth import get_user_model


User = get_user_model()


@pytest.mark.django_db
def test_student_user_can_be_created():

    user = User.objects.create_user(
        username="teststudent",
        email="student@test.com",
        password="TestPassword123",
        role="student"
    )

    assert user.username == "teststudent"

    assert user.email == "student@test.com"

    assert user.role == "student"

    assert user.check_password(
        "TestPassword123"
    )