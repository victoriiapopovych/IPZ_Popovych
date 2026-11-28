from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AssignmentViewSet, GradeViewSet


router = DefaultRouter()

router.register(
    "assignments",
    AssignmentViewSet,
    basename="assignments",
)

router.register(
    "grades",
    GradeViewSet,
    basename="grades",
)


urlpatterns = [
    path("", include(router.urls)),
]