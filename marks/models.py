from django.db import models

from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
)

from students.models import Student
from courses.models import Course


class Mark(models.Model):

    EXAM_CHOICES = [
        ("midterm", "Midterm"),
        ("final", "Final"),
        ("quiz", "Quiz"),
        ("assignment", "Assignment"),
        ("practical", "Practical"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="marks",
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="marks",
    )

    exam_type = models.CharField(
        max_length=20,
        choices=EXAM_CHOICES,
    )

    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
        ],
    )

    total_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
        ],
    )

    remarks = models.CharField(
        max_length=255,
        blank=True,
    )

    recorded_by = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_marks",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:

        ordering = [
            "-created_at",
        ]

    def __str__(self):

        return (
            f"{self.student} - "
            f"{self.course} - "
            f"{self.exam_type} - "
            f"{self.marks_obtained}/{self.total_marks}"
        )

    @property
    def percentage(self):

        if self.total_marks and self.total_marks > 0:
            return round(
                (self.marks_obtained / self.total_marks) * 100,
                2,
            )
        return 0
