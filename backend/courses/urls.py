from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    CertificateListView,
    CertificateVerifyView,
    CourseViewSet,
    DashboardView,
    LessonResourceFileView,
    LessonResourceViewSet,
    LessonViewSet,
    ModuleViewSet,
    PublicCatalogView,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("courses", CourseViewSet, basename="course")
router.register("modules", ModuleViewSet, basename="module")
router.register("lessons", LessonViewSet, basename="lesson")
router.register("lesson-resources", LessonResourceViewSet, basename="lesson-resource")

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("catalog/", PublicCatalogView.as_view(), name="catalog"),
    path("certificates/", CertificateListView.as_view(), name="certificate-list"),
    path("certificates/<str:code>/", CertificateVerifyView.as_view(), name="certificate-verify"),
    path("lesson-resources/<int:pk>/file/", LessonResourceFileView.as_view(), name="lesson-resource-file"),
    *router.urls,
]
