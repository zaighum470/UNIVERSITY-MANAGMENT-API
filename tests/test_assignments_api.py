import pytest

from datetime import timedelta

from django.utils import timezone

from assignments.models import Assignment, Submission


def make_assignment(course, due_days=7, **kwargs):
    defaults = {
        "title": "Homework 1",
        "description": "Solve the exercises",
        "due_date": timezone.now() + timedelta(days=due_days),
        "total_marks": 100,
    }
    defaults.update(kwargs)
    return Assignment.objects.create(course=course, **defaults)


@pytest.mark.django_db
def test_teacher_can_create_assignment(teacher_client, course):
    r = teacher_client.post(
        "/api/assignments/",
        {
            "title": "Homework 1",
            "description": "Solve exercises",
            "course": course.id,
            "due_date": "2026-09-01T10:00:00Z",
            "total_marks": 100,
        },
        format="json",
    )
    assert r.status_code == 201
    assert r.data["created_by_name"] == "teacherx"


@pytest.mark.django_db
def test_teacher_cannot_create_for_foreign_course(teacher_client, student_profile):
    from teachers.models import Teacher
    from courses.models import Course
    from django.contrib.auth import get_user_model

    User = get_user_model()
    fuser = User.objects.create_user(
        username="teacher5x",
        email="teacher5x@example.com",
        password="TeacherPass123",
        role="teacher",
        phone="03001112280",
    )
    fteacher = Teacher.objects.create(
        user=fuser, subject="English", salary=47000, experience=2
    )
    fcourse = Course.objects.create(
        name="English 101", code="ENG101", credits=3, teacher=fteacher
    )
    r = teacher_client.post(
        "/api/assignments/",
        {
            "title": "Essay",
            "course": fcourse.id,
            "due_date": "2026-09-01T10:00:00Z",
        },
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_cannot_create_assignment(student_client, course):
    r = student_client.post(
        "/api/assignments/",
        {
            "title": "Hack",
            "course": course.id,
            "due_date": "2026-09-01T10:00:00Z",
        },
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_teacher_upcoming_assignments(teacher_client, course):
    make_assignment(course, due_days=10)
    make_assignment(course, due_days=-3)
    r = teacher_client.get("/api/assignments/upcoming/")
    assert r.status_code == 200
    assert len(r.data) == 1


@pytest.mark.django_db
def test_student_only_sees_enrolled_course_assignments(
    student_client,
    course,
    enrollment,
    other_course,
):
    make_assignment(course, title="For my course")
    make_assignment(other_course, title="Not my course")
    r = student_client.get("/api/assignments/")
    assert r.status_code == 200
    titles = [a["title"] for a in r.data["results"]]
    assert "For my course" in titles
    assert "Not my course" not in titles


@pytest.mark.django_db
def test_student_can_submit_assignment(student_client, course, enrollment, student_profile):
    assignment = make_assignment(course)
    r = student_client.post(
        "/api/submissions/",
        {"assignment": assignment.id, "submission_text": "My answer"},
        format="json",
    )
    assert r.status_code == 201
    assert r.data["student_name"] == "studentx"
    assert r.data["status"] == "submitted"


@pytest.mark.django_db
def test_teacher_cannot_submit_assignment(teacher_client, course):
    assignment = make_assignment(course)
    r = teacher_client.post(
        "/api/submissions/",
        {"assignment": assignment.id, "submission_text": "x"},
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_cannot_double_submit(student_client, course, enrollment, student_profile):
    assignment = make_assignment(course)
    Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="first",
    )
    r = student_client.post(
        "/api/submissions/",
        {"assignment": assignment.id, "submission_text": "second"},
        format="json",
    )
    assert r.status_code == 400


@pytest.mark.django_db
def test_teacher_can_grade_submission(teacher_client, course, enrollment, student_profile):
    assignment = make_assignment(course)
    submission = Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="answer",
    )
    r = teacher_client.patch(
        f"/api/submissions/{submission.id}/",
        {"marks_awarded": 90, "feedback": "Great work"},
        format="json",
    )
    assert r.status_code == 200
    assert r.data["status"] == "graded"
    assert r.data["graded_by_name"] == "teacherx"


@pytest.mark.django_db
def test_student_cannot_grade(student_client, course, enrollment, student_profile):
    assignment = make_assignment(course)
    submission = Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="answer",
    )
    r = student_client.patch(
        f"/api/submissions/{submission.id}/",
        {"marks_awarded": 90},
        format="json",
    )
    assert r.status_code == 403


@pytest.mark.django_db
def test_teacher_can_list_assignment_submissions(
    teacher_client,
    course,
    enrollment,
    student_profile,
):
    assignment = make_assignment(course)
    Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="answer",
    )
    r = teacher_client.get(f"/api/assignments/{assignment.id}/submissions/")
    assert r.status_code == 200
    assert len(r.data) == 1


@pytest.mark.django_db
def test_student_cannot_list_all_submissions(
    student_client,
    course,
    enrollment,
    student_profile,
):
    assignment = make_assignment(course)
    Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="answer",
    )
    r = student_client.get(f"/api/assignments/{assignment.id}/submissions/")
    assert r.status_code == 403


@pytest.mark.django_db
def test_student_my_submissions(student_client, course, enrollment, student_profile):
    assignment = make_assignment(course)
    Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="answer",
    )
    r = student_client.get("/api/submissions/my-submissions/")
    assert r.status_code == 200
    assert len(r.data) == 1


@pytest.mark.django_db
def test_teacher_submission_stats(teacher_client, course, enrollment, student_profile):
    assignment = make_assignment(course)
    Submission.objects.create(
        assignment=assignment,
        student=student_profile,
        submission_text="answer",
    )
    r = teacher_client.get("/api/submissions/stats/")
    assert r.status_code == 200
    assert isinstance(r.data, list)
