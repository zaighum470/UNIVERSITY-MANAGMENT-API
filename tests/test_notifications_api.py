import pytest

from notifications.models import Notification


def notify(user, title="Test notification", message="Hello"):
    return Notification.objects.create(
        recipient=user,
        title=title,
        message=message,
    )


@pytest.mark.django_db
def test_student_can_create_notification(student_client, student_user):
    r = student_client.post(
        "/api/notifications/",
        {
            "recipient": student_user.id,
            "title": "Reminder",
            "message": "Submit your work",
        },
        format="json",
    )
    assert r.status_code == 201


@pytest.mark.django_db
def test_student_only_sees_own_notifications(student_client, student_user, other_student):
    notify(student_user, title="mine")
    notify(other_student, title="not mine")
    r = student_client.get("/api/notifications/")
    assert r.status_code == 200
    titles = [n["title"] for n in r.data["results"]]
    assert "mine" in titles
    assert "not mine" not in titles


@pytest.mark.django_db
def test_student_mine_action(student_client, student_user):
    notify(student_user)
    r = student_client.get("/api/notifications/mine/")
    assert r.status_code == 200
    assert len(r.data) == 1


@pytest.mark.django_db
def test_unread_count(student_client, student_user):
    notify(student_user)
    notify(student_user)
    notify(student_user)
    first = Notification.objects.filter(recipient=student_user).order_by("id").first()
    first.is_read = True
    first.save()
    r = student_client.get("/api/notifications/unread-count/")
    assert r.status_code == 200
    assert r.data["unread"] == 2


@pytest.mark.django_db
def test_mark_read(student_client, student_user):
    n = notify(student_user)
    r = student_client.post(f"/api/notifications/{n.id}/mark-read/")
    assert r.status_code == 200
    assert r.data["is_read"] is True


@pytest.mark.django_db
def test_student_cannot_mark_others_read(student_client, other_student):
    n = notify(other_student)
    r = student_client.post(f"/api/notifications/{n.id}/mark-read/")
    assert r.status_code == 404


@pytest.mark.django_db
def test_mark_all_read(student_client, student_user):
    notify(student_user)
    notify(student_user)
    r = student_client.post("/api/notifications/mark-all-read/")
    assert r.status_code == 200
    assert r.data["updated"] == 2


@pytest.mark.django_db
def test_admin_sees_all_notifications(admin_client, student_user, other_student):
    notify(student_user)
    notify(other_student)
    r = admin_client.get("/api/notifications/")
    assert r.status_code == 200
    assert r.data["count"] == 2
