from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from accounts.models import EmailOTP
from accounts.utils import generate_otp, create_and_send_otp

class AccountsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.register_url = reverse('register')
        self.verify_otp_url = reverse('verify_otp')
        self.login_url = reverse('login')
        self.logout_url = reverse('logout')
        self.home_url = reverse('home')

    def test_anonymous_user_redirected_from_home_to_login(self):
        """Requirement 7: Restrict home page to authenticated users."""
        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/login/' in response.url)

    def test_registration_triggers_otp_and_redirects(self):
        """Requirement 5: User registration triggers email OTP and redirects to OTP verification page."""
        post_data = {
            'username': 'john_doe',
            'email': 'john@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'password': 'Password123!',
            'confirm_password': 'Password123!'
        }
        response = self.client.post(self.register_url, post_data, follow=False)
        self.assertRedirects(response, self.verify_otp_url)

        # Verify OTP record created
        otp_record = EmailOTP.objects.filter(email='john@example.com').first()
        self.assertIsNotNone(otp_record)
        self.assertEqual(len(otp_record.otp), 6)
        self.assertFalse(otp_record.is_verified)
        self.assertTrue(otp_record.is_valid())

        # Verify session has pending data
        session = self.client.session
        self.assertEqual(session['pending_registration']['username'], 'john_doe')

    def test_verify_otp_creates_user_and_logs_in(self):
        """Requirement 5: Verification of correct OTP registers user and logs them in."""
        # Setup pending session
        session = self.client.session
        session['pending_registration'] = {
            'username': 'alice_smith',
            'email': 'alice@example.com',
            'first_name': 'Alice',
            'last_name': 'Smith',
            'password': 'AlicePassword123'
        }
        session.save()

        # Create OTP
        otp_record = EmailOTP.objects.create(
            email='alice@example.com',
            otp='123456',
            expires_at=EmailOTP.objects.none() or (EmailOTP().created_at or None) or '2030-01-01 00:00:00+00:00'
        )
        # Use utils to create valid unexpired OTP
        result = create_and_send_otp('alice@example.com', 'Alice')
        valid_otp = result['otp']

        # Post correct OTP
        response = self.client.post(self.verify_otp_url, {'otp': valid_otp}, follow=True)
        self.assertRedirects(response, self.home_url)

        # Check user exists in DB
        user = User.objects.filter(username='alice_smith').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.email, 'alice@example.com')

        # Check logged in access to home view
        response_home = self.client.get(self.home_url)
        self.assertEqual(response_home.status_code, 200)

    def test_verify_otp_invalid_code_rejected(self):
        """OTP validation fails on incorrect code."""
        session = self.client.session
        session['pending_registration'] = {
            'username': 'bob_ross',
            'email': 'bob@example.com',
            'password': 'BobPassword123'
        }
        session.save()
        create_and_send_otp('bob@example.com', 'Bob')

        response = self.client.post(self.verify_otp_url, {'otp': '000000'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='bob_ross').exists())

    def test_login_and_logout(self):
        """Requirement 6: Login, logout and session authentication."""
        user = User.objects.create_user(username='tester', email='tester@example.com', password='ValidPass123')
        
        # Test Login
        response = self.client.post(self.login_url, {'username': 'tester', 'password': 'ValidPass123'}, follow=True)
        self.assertRedirects(response, self.home_url)
        self.assertEqual(response.status_code, 200)

        # Test Logout
        response_logout = self.client.get(self.logout_url, follow=True)
        self.assertRedirects(response_logout, self.login_url)

        # Verify home is again restricted
        response_home = self.client.get(self.home_url)
        self.assertRedirects(response_home, f'{self.login_url}?next=/')
