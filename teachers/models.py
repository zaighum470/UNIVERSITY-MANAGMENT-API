from django.db import models
from accounts.models import User


class Teacher(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="teacher_profile"
    )

    subject = models.CharField(
        max_length=100
    )

    salary = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    experience = models.PositiveIntegerField()

    def __str__(self):
        return self.user.username

    class Meta:
        ordering = [
            "id",
        ]