from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import (
    FacultyViewSet,
    DepartmentViewSet,
    StudentGroupViewSet,
)


router = DefaultRouter()

router.register(
    "faculties",
    FacultyViewSet,
    basename="faculties",
)

router.register(
    "departments",
    DepartmentViewSet,
    basename="departments",
)

router.register(
    "groups",
    StudentGroupViewSet,
    basename="groups",
)


urlpatterns = [
    path("", include(router.urls)),
]