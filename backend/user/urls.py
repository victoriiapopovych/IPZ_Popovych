from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import (
    MeAPIView,
    RegisterAPIView,
    StudentViewSet,
    UserViewSet,
)


router = DefaultRouter()

router.register(
    "users",
    UserViewSet,
    basename="users",
)

router.register(
    "students",
    StudentViewSet,
    basename="students",
)


urlpatterns = [
    path(
        "",
        include(router.urls),
    ),
    path(
        "register/",
        RegisterAPIView.as_view(),
        name="register",
    ),
    path(
        "me/",
        MeAPIView.as_view(),
        name="me",
    ),
]