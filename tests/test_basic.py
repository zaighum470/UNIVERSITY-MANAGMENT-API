import pytest


@pytest.mark.django_db
def test_database_is_working():

    from django.contrib.auth import get_user_model

    User = get_user_model()

    count = User.objects.count()

    assert count >= 0