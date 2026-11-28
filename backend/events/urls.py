from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import UniversityEventViewSet


router = DefaultRouter()

router.register(
    "events",
    UniversityEventViewSet,
    basename="events",
)


urlpatterns = [
    path("", include(router.urls)),
]