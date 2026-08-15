from django.db import models
from accounts.models import User


class Student(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile"
    )
    roll_number = models.CharField(
    max_length=20,
    unique=True,
    null=True,
    blank=True
    )  
    """roll_number = models.CharField(
        max_length=50,
        unique=True
    )"""

    department = models.CharField(
        max_length=100
    )

    semester = models.PositiveIntegerField()

    cgpa = models.DecimalField(
        max_digits=3,
        decimal_places=2
    )

    teacher = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students"
    )

    def __str__(self):
        return self.user.username

    class Meta:
        ordering = [
            "id",
        ]