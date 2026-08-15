from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User
from .email_services import send_welcome_email


@receiver(post_save, sender=User)
def user_created_signal(
    sender,
    instance,
    created,
    **kwargs
):

    if created:

        send_welcome_email(instance)