# University Management System

A Django REST Framework backend for managing students, teachers, and the
teacher–student association, with JWT authentication.

## Tech Stack

- Python / Django 6.0
- Django REST Framework
- `djangorestframework-simplejwt` (JWT auth)
- `django-filter` (filtering / search / ordering)
- SQLite (default; see `student_api/settings.py`)

## Project Layout

```
university-management-system/
├── manage.py
├── student_api/                  # Project config (settings, root urls, wsgi, asgi)
├── accounts/                     # Custom User model + account views
├── students/                     # Student app (models, serializers, views, permissions, pagination)
├── teachers/                     # Teacher app
├── postman/                      # Postman collections / environments
├── media/                        # Uploaded profile pictures (MEDIA_ROOT)
└── venv/                         # Virtual environment
```

## Apps

### `accounts`
- `User` model — extends `AbstractUser`. Adds `role` (`admin` / `teacher` / `student`, default `student`), `phone`, `profile_picture`. Registered as `AUTH_USER_MODEL = "accounts.User"`.

### `students`
- `Student` model — `OneToOne` to `User`; `roll_number` (unique), `department`, `semester` (1–8), `cgpa` (0–4), `teacher` (`FK` to `teachers.Teacher`, nullable).
- Serializers: `StudentSerializer` (read), `StudentRegistrationSerializer` (signup), `StudentAdminUpdateSerializer` (admin PATCH on `/api/students/{id}/`), `StudentSelfUpdateSerializer` (student PATCH on `/me/`).
- Permission: `StudentPermission` — see matrix below.
- Pagination: `StudentPagination` — `page_size=5`, max 50.

### `teachers`
- `Teacher` model — `OneToOne` to `User`; `subject`, `salary`, `experience`.
- Serializers: `TeacherSerializer`, `TeacherRegistrationSerializer`, `TeacherAdminUpdateSerializer`, `TeacherSelfUpdateSerializer`.
- Permission: `TeacherPermission`, `TeacherRegisterPermission` (gates `/register/` to admin/superuser).
- Pagination: `TeacherPagination` — `page_size=2`, max 20.

### `courses`
- `Course` model — `name` (≥ 3 chars), `code` (unique, uppercased, ≥ 2 chars), `description`, `teacher` (FK → `teachers.Teacher`, nullable), `credits` (1–6, default 3), `created_at`, `updated_at`. Default `ordering = ["-created_at", "code"]`.
- `Enrollment` model — `student` (FK → `students.Student`), `course` (FK → `Course`), `enrolled_at`, `is_active` (default `True`). `UniqueConstraint(student, course)` so a student cannot have two active rows for the same course. Default `ordering = ["-enrolled_at"]`.
- Serializers: `CourseSerializer`, `EnrollmentSerializer`. Both include read-only denormalized fields (`teacher_name`, `student_name`, `course_name`, `course_code`).
- Permission: `CoursePermission` — admin/superuser/teacher have full access; teachers are restricted to their own courses at the object level; students are read-only.
- ViewSets: `CourseViewSet`, `EnrollmentViewSet` with filtering (`teacher`, `credits`, `student`, `course`, `is_active`), search, and ordering.
  - `CourseViewSet.get_queryset` scopes the list by role: superusers/admins see every course; teachers only see the courses assigned to their `Teacher` profile; students see everything so they can browse and enroll. `perform_create`/`perform_update` force a teacher to keep ownership of the course.
  - `EnrollmentViewSet.get_queryset` scopes rows by role: superusers/admins see all; teachers see enrollments for the courses they teach; students see only their own rows. Anonymous requests get an empty queryset.

## URL Map

Mounted in `student_api/urls.py`:

| Path | View |
|---|---|
| `admin/` | Django admin |
| `api/token/` | `TokenObtainPairView` (login → JWT) |
| `api/token/refresh/` | `TokenRefreshView` |
| `api/accounts/` | Account endpoints |
| `api/students/` | Student endpoints (see below) |
| `api/teachers/` | Teacher endpoints (see below) |
| `api/courses/` | Course endpoints (see below) |
| `api/enrollments/` | Enrollment endpoints (see below) |
| `media/*` | Uploaded files (DEBUG only) |

### Student endpoints

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/api/students/register/` | Public | Creates `User` (`role=student`) + `Student`. |
| GET | `/api/students/` | Admin / superuser | List with `?department=`, `?semester=`, `?teacher=`, `?search=`, `?ordering=`. |
| GET | `/api/students/{id}/` | Admin / superuser | Retrieve. |
| POST | `/api/students/` | Admin / superuser | Create. |
| PUT / PATCH | `/api/students/{id}/` | Admin / superuser | Uses `StudentAdminUpdateSerializer` (allows editing account fields). |
| DELETE | `/api/students/{id}/` | Admin / superuser | Cascades to `User`. |
| GET | `/api/students/me/` | Self (or admin) | Returns own profile. |
| PATCH | `/api/students/me/` | Self (or admin) | Edits `roll_number`, `department`, `semester`, `cgpa`, `teacher`, plus `profile_picture` (multipart). |

### Teacher endpoints

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/api/teachers/register/` | Admin / superuser | Creates `User` (`role=teacher`) + `Teacher`. Gated by `TeacherRegisterPermission`. |
| GET | `/api/teachers/` | Admin / superuser | List with `?subject=`, `?experience=`, `?search=`, `?ordering=`. |
| GET | `/api/teachers/{id}/` | Admin / superuser | Retrieve. |
| POST | `/api/teachers/` | Admin / superuser | Create. |
| PUT / PATCH | `/api/teachers/{id}/` | Admin / superuser | Uses `TeacherAdminUpdateSerializer`. |
| DELETE | `/api/teachers/{id}/` | Admin / superuser | Cascades to `User`. |
| GET | `/api/teachers/me/` | Self (or admin) | Returns own profile. |
| PATCH | `/api/teachers/me/` | Self (or admin) | Edits `subject`, `salary`, `experience`, plus `profile_picture` (multipart). |
| GET | `/api/teachers/me/my-students/` | Self (or admin) | Returns students actively enrolled in the teacher's own courses (`Enrollment` with `is_active=True`). Fed into the frontend "My Students" page, which groups students by `semester` and lets the teacher filter per semester. |

### Course endpoints

| Method | Path | Who | Notes |
|---|---|---|---|
| GET | `/api/courses/` | Authenticated (any role) | List with `?teacher=`, `?credits=`, `?search=`, `?ordering=`. Teachers only see courses assigned to them; students are read-only. |
| GET | `/api/courses/{id}/` | Authenticated | Retrieve. |
| POST | `/api/courses/` | Admin / superuser / teacher | Create. Teachers can only create courses assigned to themselves. |
| PUT / PATCH | `/api/courses/{id}/` | Admin / superuser; teacher only on own courses | Update. |
| DELETE | `/api/courses/{id}/` | Admin / superuser; teacher only on own courses | Delete. |
| POST | `/api/courses/{id}/enroll/` | Student | Self-enroll in the course. 403 for non-students; 400 if already actively enrolled. |
| GET | `/api/courses/my-courses/` | Student | List courses the current student is actively enrolled in. |

### Enrollment endpoints

| Method | Path | Who | Notes |
|---|---|---|---|
| GET | `/api/enrollments/` | Admin / superuser; teacher (own courses); student (own rows) | List with `?student=`, `?course=`, `?is_active=`, `?search=`, `?ordering=`. |
| GET | `/api/enrollments/{id}/` | Same scoping as list | Retrieve. |
| POST | `/api/enrollments/` | Admin / superuser / teacher | Create. (Students should use `/api/courses/{id}/enroll/`.) |
| PUT / PATCH | `/api/enrollments/{id}/` | Admin / superuser; teacher only on own courses; student on own rows | Update. |
| DELETE | `/api/enrollments/{id}/` | Admin / superuser; teacher only on own courses; student on own rows | Delete. |

## Permissions

`StudentPermission`, `TeacherPermission`, and `TeacherRegisterPermission` enforce
the following rules. Any unauthenticated request is rejected.

`TeacherRegisterPermission` is attached only to `POST /api/teachers/register/` and
allows only `is_superuser` or `role=admin`. Teachers, students, and anonymous
users are denied.

| Role | Student endpoints | Teacher endpoints | Course / Enrollment endpoints |
|---|---|---|---|
| Superuser | full CRUD on `/api/students/` + `/me/` | full CRUD on `/api/teachers/` + `/me/` + `/my-students/` + `/register/` | full CRUD on `/api/courses/` + `/api/enrollments/`; full access to `/my-courses/` and `/enroll/` |
| Admin (`role=admin`) | full CRUD on `/api/students/` + `/me/` | full CRUD on `/api/teachers/` + `/me/` + `/my-students/` + `/register/` | full CRUD on `/api/courses/` + `/api/enrollments/`; full access to `/my-courses/` and `/enroll/` |
| Student (`role=student`) | only `GET /api/students/me/` and `PATCH /api/students/me/` (student-model fields only) | none (incl. `/register/`) | read-only on `/api/courses/`; `GET /api/courses/my-courses/`; `POST /api/courses/{id}/enroll/`; read + edit own `/api/enrollments/` rows |
| Teacher (`role=teacher`) | none | only `GET/PATCH /api/teachers/me/` and `GET /api/teachers/me/my-students/` (teacher-model fields only); `/register/` is **denied** | `GET /api/courses/` shows only their own courses; full CRUD on `/api/courses/` and `/api/enrollments/` only for their own courses |

`PATCH /me/` deliberately uses a `*SelfUpdateSerializer` that does **not**
expose `username`, `email`, `phone`, or `profile_picture` — those account
fields are read-only on the read serializer and writable only by admins via
`PUT/PATCH /api/{students|teachers}/{id}/`.

## Validation Rules

Shared across registration and admin update:

- `username` — ≥ 4 chars, unique.
- `email` — unique.
- `password` — ≥ 8 chars (registration only).
- `phone` — exactly 11 digits, starts with `03`, digits only.
- `semester` — between 1 and 8.
- `cgpa` — between 0 and 4.
- `roll_number` — unique.
- Cross-field: if `semester >= 7`, then `cgpa >= 2.00`.

## Setup

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt   # if present; otherwise install Django, djangorestframework, djangorestframework-simplejwt, django-filter
python manage.py migrate
python manage.py createsuperuser  # optional, for /admin/
python manage.py runserver
```

## Authentication

JWT (SimpleJWT). Send credentials to `POST /api/token/` and use the returned
`access` token as `Authorization: Bearer <access>`. Refresh with
`POST /api/token/refresh/`.

## Example Flow

```http
# 1) Register
POST /api/students/register/
{
  "username": "ali.khan",
  "email": "ali@example.com",
  "password": "secret123",
  "phone": "03001234567",
  "roll_number": "BCS-21-001",
  "department": "Computer Science",
  "semester": 3,
  "cgpa": 3.25
}

# 2) Log in
POST /api/token/
{ "username": "ali.khan", "password": "secret123" }
# → { "access": "...", "refresh": "..." }

# 3) Read own profile
GET /api/students/me/
Authorization: Bearer <access>

# 4) Update own CGPA only (account fields rejected)
PATCH /api/students/me/
Authorization: Bearer <access>
{ "cgpa": 3.5 }
```

## Project Files of Interest

- `student_api/settings.py` — DRF defaults, JWT auth, filter backends, `AUTH_USER_MODEL`.
- `student_api/urls.py` — root URL conf and JWT routes.
- `students/urls.py`, `teachers/urls.py`, `courses/urls.py` — app routers (DefaultRouter + custom actions).
- `students/permissions.py`, `teachers/permissions.py`, `courses/permissions.py` — role/action gating.
- `students/pagination.py`, `teachers/pagination.py` — page size configs.
- `students/serializers.py`, `teachers/serializers.py`, `courses/serializers.py` — read / register / admin-update / self-update serializers.
- `students/views.py`, `teachers/views.py`, `courses/views.py` — `ModelViewSet`s with `me` (and `my-students`, `enroll`, `my-courses`) `@action`s.
- `accounts/models.py` — custom `User` with `role`, `phone`, `profile_picture`.
- `postman/` — Postman collection, environments, and flows for exercising the API.
