from django.urls import path, include

from rest_framework.routers import DefaultRouter

from .views import (
    TeacherViewSet,
    TeacherRegisterView,
)


router = DefaultRouter()

router.register(
    "",
    TeacherViewSet,
    basename="teachers"
)


urlpatterns = [

    path(
        "register/",
        TeacherRegisterView.as_view(),
        name="teacher-register"
    ),

    path(
        "",
        include(router.urls)
    ),

]