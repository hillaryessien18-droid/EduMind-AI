from django.contrib import admin

from .models import Answer, Question, Quiz, QuizAttempt


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [AnswerInline]
    list_display = ["prompt", "quiz", "type", "points"]


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "course", "lesson", "time_limit_minutes", "created_at"]
    list_filter = ["kind", "course"]
    search_fields = ["title", "course__title"]


admin.site.register(QuizAttempt)
