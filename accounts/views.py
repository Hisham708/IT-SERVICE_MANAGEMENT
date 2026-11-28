from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from .forms import UserRegistrationForm, OTPVerificationForm, UserLoginForm
from .models import EmailOTP
from .utils import create_and_send_otp

def register_view(request):
    """
    Step 1: Anonymous user fills registration form.
    Upon submission, OTP is generated and sent to email.
    User is redirected to OTP confirmation page.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            # Store validated registration data temporarily in session
            registration_data = {
                'username': form.cleaned_data['username'].strip(),
                'email': form.cleaned_data['email'].strip().lower(),
                'first_name': form.cleaned_data.get('first_name', '').strip(),
                'last_name': form.cleaned_data.get('last_name', '').strip(),
                'password': form.cleaned_data['password'],
            }
            request.session['pending_registration'] = registration_data

            # Trigger email with OTP
            result = create_and_send_otp(
                email=registration_data['email'],
                user_name=registration_data.get('first_name') or registration_data['username']
            )

            if result['mail_sent']:
                messages.success(request, f"A 6-digit OTP has been sent to {registration_data['email']}. Please check your inbox and enter it below.")
            else:
                messages.warning(
                    request, 
                    f"OTP generated for {registration_data['email']}. "
                    f"Email status: {result['error'] or 'SMTP not ready'}. "
                    f"(Fallback testing OTP: {result['otp']})"
                )

            return redirect('verify_otp')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def verify_otp_view(request):
    """
    Step 2: User confirms OTP received via email.
    If valid and unexpired, user is created in database and logged in.
    """
    if request.user.is_authenticated:
        return redirect('home')

    reg_data = request.session.get('pending_registration')
    if not reg_data:
        messages.warning(request, "No pending registration found. Please register first.")
        return redirect('register')

    email = str(reg_data.get('email', '')).strip().lower()

    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp'].strip()

            # Check matching OTP in DB (case-insensitive for email)
            otp_record = EmailOTP.objects.filter(
                email__iexact=email,
                otp=entered_otp,
                is_verified=False
            ).first()

            if otp_record and otp_record.is_valid():
                # Mark OTP as verified
                otp_record.is_verified = True
                otp_record.save()

                # Register the user
                try:
                    user = User.objects.create_user(
                        username=reg_data['username'],
                        email=reg_data['email'],
                        password=reg_data['password'],
                        first_name=reg_data.get('first_name', ''),
                        last_name=reg_data.get('last_name', '')
                    )
                    # Clear pending registration session
                    del request.session['pending_registration']

                    # Log the newly registered user in directly
                    login(request, user)
                    messages.success(request, f"Welcome to IT Services, {user.username}! Your account has been successfully verified and created.")
                    return redirect('home')

                except Exception as e:
                    messages.error(request, f"Error creating user account: {str(e)}")
                    return redirect('register')
            else:
                messages.error(request, "Invalid or expired OTP. Please try again or request a new OTP.")
    else:
        form = OTPVerificationForm()

    return render(request, 'accounts/verify_otp.html', {
        'form': form,
        'email': email,
        'username': reg_data.get('username')
    })


def resend_otp_view(request):
    """
    Resends a fresh OTP to the pending email address.
    """
    reg_data = request.session.get('pending_registration')
    if not reg_data:
        messages.warning(request, "No pending registration found. Please register first.")
        return redirect('register')

    email = str(reg_data.get('email', '')).strip().lower()
    result = create_and_send_otp(
        email=email,
        user_name=reg_data.get('first_name') or reg_data['username']
    )

    if result['mail_sent']:
        messages.success(request, f"A new OTP has been sent to {email}. Please check your inbox.")
    else:
        messages.warning(
            request, 
            f"New OTP generated for {email}. "
            f"Email status: {result['error'] or 'SMTP not ready'}. "
            f"(Fallback testing OTP: {result['otp']})"
        )

    return redirect('verify_otp')


def login_view(request):
    """
    User login with session authentication.
    Redirects unauthenticated users from protected pages to login.
    """
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.GET.get('next') or request.POST.get('next') or 'home'

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Support login with either username or email
            user = authenticate(request, username=username_or_email, password=password)
            if user is None:
                user_obj = User.objects.filter(email__iexact=username_or_email).first()
                if user_obj:
                    user = authenticate(request, username=user_obj.username, password=password)

            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                    return redirect(next_url)
                else:
                    messages.error(request, "Your account is disabled. Please contact the administrator.")
            else:
                messages.error(request, "Invalid username/email or password.")
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    """
    Logs out the user and redirects to login page with message.
    """
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('login')
