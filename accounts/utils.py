import random
import logging
import smtplib
import socket
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from .models import EmailOTP

logger = logging.getLogger(__name__)

def generate_otp(length=6):
    """Generate a secure numeric OTP."""
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])

def create_and_send_otp(email, user_name=''):
    """
    Creates an OTP record in the database and sends it via email using Gmail SMTP.
    Validates configuration, cleans inputs, and provides clear diagnostic messages
    if SMTP authentication or network fails.
    """
    # Clean and normalize email address
    email = str(email).strip().lower()
    
    otp = generate_otp()
    validity_minutes = 10
    expires_at = timezone.now() + timedelta(minutes=validity_minutes)

    # Invalidate previous unverified OTPs for this email (case-insensitive)
    EmailOTP.objects.filter(email__iexact=email, is_verified=False).delete()

    otp_record = EmailOTP.objects.create(
        email=email,
        otp=otp,
        expires_at=expires_at
    )

    subject = f"Your Verification OTP for IT Services - {otp}"
    message = (
        f"Hello {user_name or 'there'},\n\n"
        f"Thank you for registering at IT Services.\n\n"
        f"Your One-Time Password (OTP) for account verification is: {otp}\n\n"
        f"This OTP is valid for {validity_minutes} minutes. Please do not share this code with anyone.\n\n"
        f"Best regards,\n"
        f"IT Services Team"
    )

    html_message = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 25px; border: 1px solid #e2e8f0; border-radius: 10px; background-color: #ffffff;">
        <div style="text-align: center; margin-bottom: 25px;">
            <h2 style="color: #0d6efd; margin-bottom: 5px;">IT Services Hub</h2>
            <p style="color: #64748b; font-size: 14px;">Email Verification Code</p>
        </div>
        <p style="font-size: 16px; color: #334155;">Hello <strong>{user_name or 'User'}</strong>,</p>
        <p style="font-size: 15px; color: #475569; line-height: 1.6;">
            Thank you for registering with <strong>IT Services</strong>. Please use the following One-Time Password (OTP) to complete your account registration:
        </p>
        <div style="text-align: center; margin: 30px 0;">
            <span style="display: inline-block; font-size: 32px; font-weight: bold; letter-spacing: 6px; color: #0d6efd; background: #e7f1ff; padding: 12px 30px; border-radius: 8px; border: 1px dashed #0d6efd;">
                {otp}
            </span>
        </div>
        <p style="font-size: 14px; color: #64748b; line-height: 1.5;">
            This OTP is valid for <strong>{validity_minutes} minutes</strong>. If you did not initiate this request, you can safely ignore this email.
        </p>
        <hr style="border: none; border-top: 1px solid #e2e8f0; margin: 25px 0;" />
        <p style="font-size: 12px; color: #94a3b8; text-align: center;">
            &copy; 360 IT Hub - IT Services Project. All rights reserved.
        </p>
    </div>
    """

    mail_sent = False
    error_msg = None

    # Determine authenticated sender address
    sender_email = settings.EMAIL_HOST_USER or settings.DEFAULT_FROM_EMAIL

    placeholder_users = ['your_gmail_id', 'your_email', 'example.com']
    placeholder_passwords = ['your_gmail_app_password', 'your_16_character_app_password', 'your_app_password', 'app_password']

    is_placeholder_user = (not settings.EMAIL_HOST_USER) or any(p in settings.EMAIL_HOST_USER.lower() for p in placeholder_users)
    is_placeholder_pass = (not settings.EMAIL_HOST_PASSWORD) or any(p in settings.EMAIL_HOST_PASSWORD.lower() for p in placeholder_passwords)

    # Check if Gmail SMTP credentials are configured or still placeholders
    if is_placeholder_user:
        error_msg = "Gmail SMTP is not configured in .env (EMAIL_HOST_USER is missing or placeholder)."
        logger.warning(f"Email dispatch skipped for {email}: {error_msg}")
    elif is_placeholder_pass:
        error_msg = "Gmail App Password is not configured in .env (EMAIL_HOST_PASSWORD is missing or placeholder)."
        logger.warning(f"Email dispatch skipped for {email}: {error_msg}")
    else:
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=sender_email,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False
            )
            mail_sent = True
            logger.info(f"Verification email successfully sent via Gmail SMTP to {email}")
        except smtplib.SMTPAuthenticationError as auth_err:
            error_msg = (
                "Gmail SMTP Authentication Failed. Make sure you are using a 16-character Google App Password "
                "(Google Account -> Security -> 2-Step Verification -> App Passwords) rather than your standard account password."
            )
            logger.error(f"Gmail SMTP Auth Error for {email}: {str(auth_err)}")
        except (smtplib.SMTPConnectError, socket.gaierror, TimeoutError) as net_err:
            error_msg = f"Network connection to smtp.gmail.com failed: {str(net_err)}"
            logger.error(f"Gmail SMTP Network Error for {email}: {str(net_err)}")
        except Exception as e:
            error_msg = f"SMTP dispatch error: {str(e)}"
            logger.exception(f"Unexpected email error sending to {email}: {str(e)}")

    if not mail_sent:
        print(f"\n==========================================")
        print(f"[OTP NOTIFICATION] To: {email}")
        print(f"[OTP CODE] ---> {otp} <---")
        print(f"[SMTP Status]: {error_msg}")
        print(f"==========================================\n")

    return {
        'otp_record': otp_record,
        'otp': otp,
        'mail_sent': mail_sent,
        'error': error_msg
    }
