from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import CourseViewSet, EnrollmentViewSet


router = DefaultRouter()

router.register(
    "courses",
    CourseViewSet,
    basename="courses"
)

urlpatterns = router.urls

enroll_router = DefaultRouter()

enroll_router.register(
    "enrollments",
    EnrollmentViewSet,
    basename="enrollments"
)

enroll_urlpatterns = enroll_router.urls