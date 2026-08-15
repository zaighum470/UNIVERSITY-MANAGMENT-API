import pytest


@pytest.mark.django_db
def test_admin_lists_teachers(admin_client, teacher_user):
    r = admin_client.get("/api/teachers/")
    assert r.status_code == 200
    usernames = [t["username"] for t in r.data["results"]]
    assert "teacherx" in usernames


@pytest.mark.django_db
def test_student_cannot_list_teachers(student_client):
    r = student_client.get("/api/teachers/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_teacher_can_read_own_profile(teacher_client):
    r = teacher_client.get("/api/teachers/me/")
    assert r.status_code == 200
    assert r.data["username"] == "teacherx"
    assert r.data["subject"] == "Mathematics"


@pytest.mark.django_db
def test_teacher_can_patch_own_profile(teacher_client):
    r = teacher_client.patch(
        "/api/teachers/me/",
        {"subject": "Physics"},
        format="json",
    )
    assert r.status_code == 200
    assert r.data["subject"] == "Physics"


@pytest.mark.django_db
def test_student_cannot_read_teacher_profile(student_client):
    r = student_client.get("/api/teachers/me/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_admin_can_read_teacher_detail(admin_client, teacher_profile):
    r = admin_client.get(f"/api/teachers/{teacher_profile.id}/")
    assert r.status_code == 200
    assert r.data["username"] == "teacherx"


@pytest.mark.django_db
def test_admin_can_delete_teacher(admin_client, teacher_profile):
    r = admin_client.delete(f"/api/teachers/{teacher_profile.id}/")
    assert r.status_code == 204


@pytest.mark.django_db
def test_teacher_my_students_returns_enrolled(teacher_client, enrollment, student_user):
    r = teacher_client.get("/api/teachers/my-students/")
    assert r.status_code == 200
    usernames = [s["username"] for s in r.data]
    assert "studentx" in usernames


@pytest.mark.django_db
def test_teacher_my_students_excludes_others(teacher_client, course, other_student):
    r = teacher_client.get("/api/teachers/my-students/")
    assert r.status_code == 200
    usernames = [s["username"] for s in r.data]
    assert "student2" not in usernames


@pytest.mark.django_db
def test_statistics_admin_only(admin_client, teacher_user):
    r = admin_client.get("/api/teachers/statistics/")
    assert r.status_code == 200
    assert any(t["username"] == "teacherx" for t in r.data)


@pytest.mark.django_db
def test_statistics_forbidden_for_teacher(teacher_client):
    r = teacher_client.get("/api/teachers/statistics/")
    assert r.status_code == 403
