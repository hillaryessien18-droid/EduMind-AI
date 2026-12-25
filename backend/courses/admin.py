from django.contrib import admin

from .models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, LessonResource, Module


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["title", "instructor", "category", "status", "price", "created_at"]
    list_filter = ["status", "category", "level"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ["title"]}


admin.site.register([Category, Module, Lesson, Enrollment, LessonProgress])


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ["code", "student_name", "course_title", "issued_at"]
    search_fields = ["code", "student_name", "course_title"]
    readonly_fields = ["code", "issued_at"]


@admin.register(LessonResource)
class LessonResourceAdmin(admin.ModelAdmin):
    list_display = ["title", "file_name", "lesson", "file_size", "download_count", "created_at"]
    search_fields = ["title", "file_name", "lesson__title"]
    readonly_fields = ["file_name", "file_size", "content_type", "download_count", "uploaded_by", "created_at"]
