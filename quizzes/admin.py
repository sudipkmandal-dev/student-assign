from django.contrib import admin
from .models import Quiz, Question, QuizAttempt, QuizAnswer


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "teacher", "is_published", "created_at")
    list_filter = ("is_published", "subject")
    search_fields = ("title", "subject", "teacher__username")
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("quiz", "order", "text", "correct_option", "marks")
    list_filter = ("correct_option",)
    search_fields = ("text", "quiz__title")


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("quiz", "student", "score", "total_marks", "submitted_at")
    list_filter = ("quiz",)
    search_fields = ("student__username", "quiz__title")


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question", "selected_option", "is_correct", "marks_awarded")
    list_filter = ("is_correct",)
