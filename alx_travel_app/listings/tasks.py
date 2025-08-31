from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from .models import Booking
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_booking_confirmation_email(booking_id):
    """Send booking confirmation email to user"""
    try:
        booking = Booking.objects.get(id=booking_id)
        user = booking.user
        destination = booking.destination
        
        subject = f"Booking Confirmed - {destination.name}"
        
        # Email content
        message = f"""
        Dear {user.get_full_name() or user.username},
        
        Your booking for {destination.name} has been confirmed!
        
        Booking Details:
        - Booking Reference: {booking.booking_reference}
        - Destination: {destination.name}
        - Check-in Date: {booking.check_in_date}
        - Check-out Date: {booking.check_out_date}
        - Number of Guests: {booking.number_of_guests}
        - Total Amount: {booking.total_amount}
        - Status: {booking.status}
        
        We're excited to have you on this journey! Please review your booking details above.
        
        If you have any questions or need to make changes, please don't hesitate to contact our support team.
        
        Thank you for choosing ALX Travel!
        
        Best regards,
        ALX Travel Team
        """
        
        # Send email
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        
        logger.info(f"Booking confirmation email sent to {user.email} for booking {booking.booking_reference}")
        return True
        
    except Booking.DoesNotExist:
        logger.error(f"Booking with ID {booking_id} not found")
        return False
    except Exception as e:
        logger.error(f"Error sending booking confirmation email: {str(e)}")
        return False


@shared_task
def send_booking_cancellation_email(booking_id):
    """Send booking cancellation email to user"""
    try:
        booking = Booking.objects.get(id=booking_id)
        user = booking.user
        destination = booking.destination
        
        subject = f"Booking Cancelled - {destination.name}"
        
        message = f"""
        Dear {user.get_full_name() or user.username},
        
        Your booking for {destination.name} has been cancelled.
        
        Cancelled Booking Details:
        - Booking Reference: {booking.booking_reference}
        - Destination: {destination.name}
        - Check-in Date: {booking.check_in_date}
        - Check-out Date: {booking.check_out_date}
        
        If you did not request this cancellation or have any questions, please contact our support team immediately.
        
        We hope to see you on another adventure soon!
        
        Best regards,
        ALX Travel Team
        """
        
        # Send email
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        
        logger.info(f"Booking cancellation email sent to {user.email} for booking {booking.booking_reference}")
        return True
        
    except Booking.DoesNotExist:
        logger.error(f"Booking with ID {booking_id} not found")
        return False
    except Exception as e:
        logger.error(f"Error sending booking cancellation email: {str(e)}")
        return False


@shared_task
def send_booking_reminder_email(booking_id):
    """Send booking reminder email to user before check-in"""
    try:
        booking = Booking.objects.get(id=booking_id)
        user = booking.user
        destination = booking.destination
        
        subject = f"Upcoming Trip Reminder - {destination.name}"
        
        message = f"""
        Dear {user.get_full_name() or user.username},
        
        This is a friendly reminder about your upcoming trip to {destination.name}!
        
        Trip Details:
        - Booking Reference: {booking.booking_reference}
        - Destination: {destination.name}
        - Check-in Date: {booking.check_in_date}
        - Check-out Date: {booking.check_out_date}
        - Number of Guests: {booking.number_of_guests}
        
        Please ensure you have all necessary travel documents and arrive on time for check-in.
        
        Have a wonderful trip!
        
        Best regards,
        ALX Travel Team
        """
        
        # Send email
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        
        logger.info(f"Booking reminder email sent to {user.email} for booking {booking.booking_reference}")
        return True
        
    except Booking.DoesNotExist:
        logger.error(f"Booking with ID {booking_id} not found")
        return False
    except Exception as e:
        logger.error(f"Error sending booking reminder email: {str(e)}")
        return False
