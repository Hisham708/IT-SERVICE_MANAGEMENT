"""
Diagnostic and test script for Gmail SMTP configuration.
Usage:
    python test_email.py [recipient_email@example.com]
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Ensure .env is explicitly loaded with override=True
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env', override=True)

import smtplib
import socket
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'it_services.settings')
django.setup()

from django.conf import settings
from django.core.mail import send_mail
from accounts.utils import create_and_send_otp

def run_smtp_diagnostic(recipient=None):
    print("\n" + "=" * 65)
    print("      GMAIL SMTP & OTP VERIFICATION DIAGNOSTIC TOOL")
    print("=" * 65)

    host = getattr(settings, 'EMAIL_HOST', 'smtp.gmail.com')
    port = getattr(settings, 'EMAIL_PORT', 587)
    use_tls = getattr(settings, 'EMAIL_USE_TLS', True)
    use_ssl = getattr(settings, 'EMAIL_USE_SSL', False)
    host_user = getattr(settings, 'EMAIL_HOST_USER', '')
    host_pass = getattr(settings, 'EMAIL_HOST_PASSWORD', '')
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', '')

    print(f"[*] Loaded .env file   : {BASE_DIR / '.env'}")
    print(f"[*] EMAIL_BACKEND      : {settings.EMAIL_BACKEND}")
    print(f"[*] EMAIL_HOST         : {host}")
    print(f"[*] EMAIL_PORT         : {port}")
    print(f"[*] EMAIL_USE_TLS      : {use_tls}")
    print(f"[*] EMAIL_USE_SSL      : {use_ssl}")
    print(f"[*] EMAIL_HOST_USER    : {host_user or '(NOT CONFIGURED)'}")
    print(f"[*] EMAIL_HOST_PASSWORD: {'*' * len(host_pass) if host_pass else '(NOT CONFIGURED)'} ({len(host_pass)} chars)")
    print(f"[*] DEFAULT_FROM_EMAIL : {from_email or '(NOT CONFIGURED)'}")
    print("-" * 65)

    placeholder_users = ['your_gmail_id', 'your_email', 'example.com']
    placeholder_passwords = ['your_gmail_app_password', 'your_16_character_app_password', 'your_app_password', 'app_password']

    is_placeholder_user = (not host_user) or any(p in host_user.lower() for p in placeholder_users)
    is_placeholder_pass = (not host_pass) or any(p in host_pass.lower() for p in placeholder_passwords)

    if is_placeholder_user:
        print("\n[!] CRITICAL: EMAIL_HOST_USER in .env is still set to placeholder:")
        print(f"    Current value: '{host_user}'")
        print("    -> Open .env and replace it with your actual Gmail address:")
        print("       EMAIL_HOST_USER=myname@gmail.com")
        print("=" * 65)
        return False

    if is_placeholder_pass:
        print("\n[!] CRITICAL: EMAIL_HOST_PASSWORD in .env is still set to placeholder:")
        print(f"    Current value: '{host_pass}'")
        print("    -> Open .env and replace it with your 16-character Google App Password:")
        print("       EMAIL_HOST_PASSWORD=abcdefghijklmnop")
        print("    -> In your Google Account: Security -> 2-Step Verification -> App Passwords")
        print("=" * 65)
        return False

    target_email = recipient or host_user
    print(f"\n[1/4] Testing DNS and socket connection to {host}:{port}...")
    try:
        s = smtplib.SMTP(host, port, timeout=getattr(settings, 'EMAIL_TIMEOUT', 15))
        print("      [OK] Socket connected successfully to Google SMTP.")
    except Exception as e:
        print(f"      [FAIL] Could not connect to {host}:{port}: {e}")
        return False

    print("\n[2/4] Testing STARTTLS encryption handshake...")
    try:
        s.ehlo()
        if use_tls:
            s.starttls()
            s.ehlo()
            print("      [OK] STARTTLS handshaking successful.")
    except Exception as e:
        print(f"      [FAIL] TLS handshake failed: {e}")
        try:
            s.quit()
        except:
            pass
        return False

    print(f"\n[3/4] Authenticating with Google SMTP server as '{host_user}'...")
    try:
        s.login(host_user, host_pass)
        print("      [OK] Google SMTP Authentication SUCCESSFUL!")
        s.quit()
    except smtplib.SMTPAuthenticationError as e:
        print(f"      [FAIL] Authentication failed: {e}")
        print("      -> Verify that 2-Step Verification is active on your Google Account.")
        print("      -> Verify that you are using a 16-character App Password, NOT your regular password.")
        return False
    except Exception as e:
        print(f"      [FAIL] Unexpected auth error: {e}")
        return False

    print(f"\n[4/4] Sending live OTP test email to '{target_email}'...")
    result = create_and_send_otp(target_email, 'Test User')
    if result['mail_sent']:
        print(f"      [SUCCESS] Verification OTP email successfully delivered to '{target_email}'!")
        print(f"      -> Generated OTP: {result['otp']}")
        print(f"      -> Check your Gmail Inbox and Spam folder now.")
        print("=" * 65 + "\n")
        return True
    else:
        print(f"      [FAIL] Could not send test email: {result['error']}")
        print(f"      -> Generated OTP: {result['otp']}")
        print("=" * 65 + "\n")
        return False

if __name__ == '__main__':
    recipient_arg = sys.argv[1] if len(sys.argv) > 1 else None
    run_smtp_diagnostic(recipient_arg)
