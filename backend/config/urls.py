from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

from user.views import CustomTokenObtainPairView


urlpatterns = [
    path(
        "admin/",
        admin.site.urls,
    ),

    # Swagger
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui",
    ),

    # Authentication
    path(
        "api/token/",
        CustomTokenObtainPairView.as_view(),
        name="token-obtain-pair",
    ),

    path(
        "api/token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),

    # User API
    path(
        "api/user/",
        include("user.urls"),
    ),

    path(
    "api/academic/",
    include("academic.urls"),
    ),

    path(
    "api/course/",
    include("course.urls"),
    ),

    path(
    "api/schedule/",
    include("schedule.urls"),
    ),

    path(
    "api/grades/",
    include("grades.urls"),
    ),

    path(
    "api/events/",
    include("events.urls"),
    ),

    path(
    "api/notifications/",
    include("notifications.urls"),
    ),

    path(
    "api/audit/",
    include("audit.urls"),
    ),
]