from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from services.models import Service
from subscriptions.models import Subscription

class SubscriptionsAndRazorpayTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='subscriber1', 
            email='subscriber1@example.com', 
            password='SubPass123!',
            first_name='Sub',
            last_name='Scriber'
        )
        self.client.login(username='subscriber1', password='SubPass123!')

        self.service = Service.objects.create(
            name='DevOps & Kubernetes Setup',
            package='Enterprise',
            payment_terms='Monthly',
            price=Decimal('20000.00'),
            tax_percentage=Decimal('18.00'),
            active=True
        )
        self.subscribe_url = reverse('subscribe', args=[self.service.id])
        self.callback_url = reverse('payment_callback')

    def test_subscription_page_displays_net_price_and_gst(self):
        """
        Requirement 13:
        Subscription page asking for address, displaying net price with GST defined in service instance.
        Add 'Subscribe' button to the page.
        """
        response = self.client.get(self.subscribe_url)
        self.assertEqual(response.status_code, 200)

        # Net price = 20000, GST = 3600 (18%), Total = 23600
        self.assertContains(response, '20000')
        self.assertContains(response, '18.00')
        self.assertContains(response, '3600')
        self.assertContains(response, '23600')
        self.assertContains(response, 'Billing Address')
        self.assertContains(response, 'Subscribe & Pay')

    def test_subscription_form_post_creates_pending_subscription_and_checkout(self):
        """
        Requirement 13 & 14:
        On clicking Subscribe, creates order and renders Razorpay checkout.
        """
        post_data = {
            'billing_name': 'Sub Scriber',
            'billing_email': 'subscriber1@example.com',
            'billing_phone': '9876543210',
            'billing_address': 'Plot 45, Tech City, Sector 5',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'pincode': '560100',
        }
        response = self.client.post(self.subscribe_url, post_data)
        self.assertEqual(response.status_code, 200)

        subscription = Subscription.objects.filter(user=self.user, service=self.service).first()
        self.assertIsNotNone(subscription)
        self.assertEqual(subscription.payment_status, 'Pending')
        self.assertEqual(subscription.net_price, Decimal('20000.00'))
        self.assertEqual(subscription.gst_amount, Decimal('3600.00'))
        self.assertEqual(subscription.total_amount, Decimal('23600.00'))
        self.assertTrue(subscription.razorpay_order_id.startswith('order_'))

        # Checkout page rendered with razorpay order ID and payment script
        self.assertContains(response, subscription.razorpay_order_id)
        self.assertContains(response, 'checkout.razorpay.com')

    def test_payment_callback_success(self):
        """
        Requirement 15 & 16:
        Configure callback function. Store transaction details on success in Subscription model instance.
        """
        subscription = Subscription.objects.create(
            user=self.user,
            service=self.service,
            billing_name='Sub Scriber',
            billing_email='subscriber1@example.com',
            billing_phone='9876543210',
            billing_address='Plot 45, Tech City',
            city='Bengaluru',
            state='Karnataka',
            pincode='560100',
            net_price=Decimal('20000.00'),
            gst_rate=Decimal('18.00'),
            gst_amount=Decimal('3600.00'),
            total_amount=Decimal('23600.00'),
            razorpay_order_id='order_local_test_123',
            payment_status='Pending'
        )

        callback_payload = {
            'razorpay_order_id': 'order_local_test_123',
            'razorpay_payment_id': 'pay_mock_987654321',
            'razorpay_signature': 'simulated_test_signature_valid'
        }

        response = self.client.post(self.callback_url, callback_payload, follow=True)
        self.assertEqual(response.status_code, 200)

        subscription.refresh_from_db()
        self.assertEqual(subscription.payment_status, 'Success')
        self.assertEqual(subscription.razorpay_payment_id, 'pay_mock_987654321')
        self.assertIsNotNone(subscription.transaction_details)
        self.assertEqual(subscription.transaction_details.get('status'), 'captured')

        # Verify receipt page
        success_url = reverse('payment_success', args=[subscription.id])
        receipt_resp = self.client.get(success_url)
        self.assertEqual(receipt_resp.status_code, 200)
        self.assertContains(receipt_resp, 'Payment Receipt')
        self.assertContains(receipt_resp, 'pay_mock_987654321')
        self.assertContains(receipt_resp, '23600')

    def test_payment_callback_failure(self):
        """Callback handles payment failure gracefully."""
        subscription = Subscription.objects.create(
            user=self.user,
            service=self.service,
            billing_name='Sub Scriber',
            billing_email='subscriber1@example.com',
            billing_phone='9876543210',
            billing_address='Plot 45, Tech City',
            net_price=Decimal('20000.00'),
            gst_rate=Decimal('18.00'),
            gst_amount=Decimal('3600.00'),
            total_amount=Decimal('23600.00'),
            razorpay_order_id='order_test_fail_456',
            payment_status='Pending'
        )

        fail_payload = {
            'razorpay_order_id': 'order_test_fail_456',
            'error[code]': 'BAD_REQUEST_ERROR',
            'error[description]': 'Payment was failed by user card decline'
        }
        response = self.client.post(self.callback_url, fail_payload, follow=True)
        self.assertEqual(response.status_code, 200)

        subscription.refresh_from_db()
        self.assertEqual(subscription.payment_status, 'Failed')
