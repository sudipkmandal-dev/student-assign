from django.contrib import admin
from .models import Assignment, AssignmentSubmission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = (
        "subject",
        "title",
        "teacher_name",
        "due_date",
        "created_at",
    )

    search_fields = (
        "subject",
        "title",
        "teacher_name",
    )

    list_filter = (
        "subject",
        "due_date",
    )


@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):

    list_display = (
        "assignment",
        "student",
        "submitted_at",
    )

    search_fields = (
        "student__username",
    )


