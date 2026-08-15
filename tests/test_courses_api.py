import pytest


@pytest.mark.django_db
def test_admin_lists_all_courses(admin_client, course, other_course):
    r = admin_client.get("/api/courses/")
    assert r.status_code == 200
    codes = [c["code"] for c in r.data["results"]]
    assert "MATH101" in codes
    assert "CALC201" in codes


@pytest.mark.django_db
def test_teacher_only_sees_own_courses(teacher_client, course, other_course):
    r = teacher_client.get("/api/courses/")
    assert r.status_code == 200
    codes = [c["code"] for c in r.data["results"]]
    assert "MATH101" in codes
    assert "CALC201" not in codes


@pytest.mark.django_db
def test_student_can_browse_all_courses(student_client, course, other_course):
    r = student_client.get("/api/courses/")
    assert r.status_code == 200
    codes = [c["code"] for c in r.data["results"]]
    assert "MATH101" in codes
    assert "CALC201" in codes


@pytest.mark.django_db
def test_teacher_can_create_own_course(teacher_client, teacher_profile):
    r = teacher_client.post(
        "/api/courses/",
        {"name": "Geometry", "code": "GEO301", "credits": 3},
        format="json",
    )
    assert r.status_code == 201
    assert r.data["teacher"] == teacher_profile.id


@pytest.mark.django_db
def test_teacher_cannot_create_duplicate_code(teacher_client, course):
    r = teacher_client.post(
        "/api/courses/",
        {"name": "Duplicate", "code": "math101", "credits": 3},
        format="json",
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_student_cannot_create_course(student_client):
    r = student_client.post(
        "/api/courses/",
        {"name": "Physics 1", "code": "PHY101", "credits": 3},
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_teacher_can_update_own_course(teacher_client, course):
    r = teacher_client.patch(
        f"/api/courses/{course.id}/",
        {"credits": 4},
        format="json",
    )
    assert r.status_code == 200
    assert r.data["credits"] == 4


@pytest.mark.django_db
def test_student_cannot_update_course(student_client, course):
    r = student_client.patch(
        f"/api/courses/{course.id}/",
        {"name": "Hacked"},
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_teacher_can_delete_own_course(teacher_client, course):
    r = teacher_client.delete(f"/api/courses/{course.id}/")
    assert r.status_code == 204


@pytest.mark.django_db
def test_student_can_enroll(student_client, course, student_profile):
    r = student_client.post(f"/api/courses/{course.id}/enroll/")
    assert r.status_code == 201
    assert r.data["student"] == student_profile.id


@pytest.mark.django_db
def test_student_cannot_double_enroll(student_client, course, student_profile, enrollment):
    r = student_client.post(f"/api/courses/{course.id}/enroll/")
    assert r.status_code == 400


@pytest.mark.django_db
def test_teacher_cannot_enroll_student(teacher_client, course):
    r = teacher_client.post(f"/api/courses/{course.id}/enroll/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_my_courses(student_client, enrollment):
    r = student_client.get("/api/courses/my-courses/")
    assert r.status_code == 200
    codes = [c["code"] for c in r.data]
    assert "MATH101" in codes


@pytest.mark.django_db
def test_teacher_cannot_my_courses(teacher_client):
    r = teacher_client.get("/api/courses/my-courses/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_admin_can_see_all_courses_count(admin_client, course, other_course):
    r = admin_client.get("/api/courses/")
    assert r.status_code == 200
    assert r.data["count"] == 2
