# core/utils.py
from django.core.mail import send_mail
def send_order_email(user_email, subject, body):
    # placeholder: configure EMAIL settings in settings.py for real use
    send_mail(subject, body, "noreply@example.com", [user_email], fail_silently=True)
