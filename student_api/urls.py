from django.contrib import admin

from django.urls import (
    path,
    include
)

from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from courses import urls as courses_urls

from . import views as app_views


urlpatterns = [

    path(
        "admin/",
        admin.site.urls
    ),

    # Accounts
    path(
        "api/accounts/",
        include("accounts.urls")
    ),

    # Students
    path(
        "api/students/",
        include("students.urls")
    ),

    # Teachers
    path(
        "api/teachers/",
        include("teachers.urls")
    ),

    # JWT
     path(
        "api/accounts/login/",
        TokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),


    path(
        "api/token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh"
    ),
    path(
        "api/",
        include("courses.urls")
    ),
    path(
        "api/",
        include(
            courses_urls.enroll_urlpatterns
        )
    ),
    path(
    "api/",
    include("attendance.urls")
),
    path(
        "api/",
        include("marks.urls")
    ),
    path(
        "api/",
        include("assignments.urls")
    ),
    path(
        "api/",
        include("notifications.urls")
    ),

    # Frontend (vanilla HTML / CSS / JS)
    path(
        "frontend/<path:path>",
        app_views.frontend_assets,
        name="frontend-assets"
    ),
    path(
        "",
        app_views.index,
        name="frontend-index"
    ),

    # OpenAPI schema
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    # Swagger UI
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui",
    ),

    # ReDoc
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(
            url_name="schema"
        ),
        name="redoc",
    ),
]



if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )