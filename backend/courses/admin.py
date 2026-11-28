from django.contrib import admin

from .models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, Module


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
