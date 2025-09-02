from django.urls import path, include
from .views import StudentViewSet, UniversityViewSet, CourseViewSet
from rest_framework.routers import DefaultRouter


router = DefaultRouter()
router.register(r"students", StudentViewSet, basename="student")
router.register(r"universities", UniversityViewSet, basename="university")
router.register(r"courses", CourseViewSet, basename="course")

urlpatterns = [
    path('', include(router.urls)),
]
