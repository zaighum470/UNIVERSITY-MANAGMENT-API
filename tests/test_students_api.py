import pytest


@pytest.mark.django_db
def test_admin_lists_students(admin_client, student_user, other_student):
    r = admin_client.get("/api/students/")
    assert r.status_code == 200
    usernames = [s["username"] for s in r.data["results"]]
    assert "studentx" in usernames
    assert "student2" in usernames


@pytest.mark.django_db
def test_anonymous_cannot_list_students(api_client):
    r = api_client.get("/api/students/")
    assert r.status_code in (401, 403)


@pytest.mark.django_db
def test_student_cannot_list_students(student_client):
    r = student_client.get("/api/students/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_can_read_own_profile(student_client):
    r = student_client.get("/api/students/me/")
    assert r.status_code == 200
    assert r.data["username"] == "studentx"
    assert r.data["semester"] == 5


@pytest.mark.django_db
def test_student_can_patch_own_profile(student_client):
    r = student_client.patch(
        "/api/students/me/",
        {"semester": 6},
        format="json",
    )
    assert r.status_code == 200
    assert r.data["semester"] == 6


@pytest.mark.django_db
def test_teacher_cannot_read_student_profile(teacher_client):
    r = teacher_client.get("/api/students/me/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_admin_can_read_student_detail(admin_client, student_profile):
    r = admin_client.get(f"/api/students/{student_profile.id}/")
    assert r.status_code == 200
    assert r.data["username"] == "studentx"


@pytest.mark.django_db
def test_admin_can_patch_student(admin_client, student_profile):
    r = admin_client.patch(
        f"/api/students/{student_profile.id}/",
        {"department": "Physics"},
        format="json",
    )
    assert r.status_code == 200


@pytest.mark.django_db
def test_student_cannot_patch_other_student(student_client, other_student):
    from students.models import Student

    r = student_client.patch(
        f"/api/students/{Student.objects.get(user=other_student).id}/",
        {"department": "Physics"},
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_admin_can_delete_student(admin_client, student_profile):
    r = admin_client.delete(f"/api/students/{student_profile.id}/")
    assert r.status_code == 204


@pytest.mark.django_db
def test_admin_top_students(admin_client, student_user):
    r = admin_client.get("/api/students/top_students/")
    assert r.status_code == 200


@pytest.mark.django_db
def test_student_filter_by_department(admin_client, student_user, other_student):
    r = admin_client.get("/api/students/?department=Computer+Science")
    assert r.status_code == 200
    usernames = [s["username"] for s in r.data["results"]]
    assert usernames == ["studentx"]
