import requests
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import User


@receiver(post_save, sender=User)
def send_signup_email(sender, instance, created, **kwargs):

    if created:
        requests.post(
            "http://localhost:3000/dev/send-email",
            json={
                "email": instance.email,
                "action": "SIGNUP_WELCOME"
            }
        )