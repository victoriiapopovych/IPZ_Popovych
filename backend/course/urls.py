from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .views import (
    CourseOfferingViewSet,
    CourseViewSet,
)


router = DefaultRouter()

router.register(
    "courses",
    CourseViewSet,
    basename="courses",
)

router.register(
    "offerings",
    CourseOfferingViewSet,
    basename="course-offerings",
)


urlpatterns = [
    path("", include(router.urls)),
]