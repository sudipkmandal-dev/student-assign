from django.db import models
from django.contrib.auth.models import User


class Assignment(models.Model):

    subject = models.CharField(max_length=100)

    title = models.CharField(max_length=200)

    description = models.TextField()

    due_date = models.DateField()

    assignment_file = models.FileField(
        upload_to="assignments/"
    )

    teacher_name = models.CharField(max_length=100)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return self.title


class AssignmentSubmission(models.Model):

    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Submitted', 'Submitted'),
        ('Reviewed', 'Reviewed'),
    )

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE
    )

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    submission_file = models.FileField(
        upload_to="submissions/"
    )

    comment = models.TextField(
        blank=True,
        null=True
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    marks = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    feedback = models.TextField(
        null=True,
        blank=True
    )

    # নতুন স্ট্যাটাস ফিল্ড যোগ করা হলো
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Submitted',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.student.username