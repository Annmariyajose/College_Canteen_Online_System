from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def send_reservation_email(reservation, request=None, subject_prefix="Reservation Received"):
    """
    Sends an email to the user regarding their reservation.
    """
    subject = f"{subject_prefix} - Order #{reservation.id}"
    context = {
        'reservation': reservation,
        'user': reservation.user,
        'request': request,
    }
    
    # We can use a template for better professional look
    html_message = render_to_string('reservations/emails/reservation_notification.html', context)
    plain_message = strip_tags(html_message)
    from_email = settings.DEFAULT_FROM_EMAIL
    to_email = [reservation.user.email]

    try:
        send_mail(
            subject,
            plain_message,
            from_email,
            to_email,
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
