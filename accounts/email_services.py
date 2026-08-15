from django.conf import settings
from django.core.mail import send_mail


def send_welcome_email(user):

    if not user.email:
        return

    send_mail(
        subject="Welcome to University Management System",

        message=(
            f"Hello {user.username},\n\n"
            f"Your {user.role} account has been "
            f"created successfully.\n\n"
            f"Welcome to the University Management System.\n\n"
            f"Regards,\n"
            f"University Management System"
        ),

        from_email=settings.DEFAULT_FROM_EMAIL,

        recipient_list=[
            user.email
        ],

        fail_silently=False
    )
