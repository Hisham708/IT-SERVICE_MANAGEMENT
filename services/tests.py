from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from services.models import Service

class ServicesCRUDAndVisibilityTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testclient', password='ClientPassword123')
        self.client.login(username='testclient', password='ClientPassword123')

        # Active service
        self.active_service = Service.objects.create(
            name='Cloud Migration Standard',
            package='Standard',
            payment_terms='Monthly',
            price=Decimal('10000.00'),
            tax_percentage=Decimal('18.00'),
            active=True,
            description='Active standard package description.'
        )

        # Inactive service
        self.inactive_service = Service.objects.create(
            name='Legacy Server Maintenance',
            package='Basic',
            payment_terms='Quarterly',
            price=Decimal('5000.00'),
            tax_percentage=Decimal('18.00'),
            active=False,
            description='Inactive service description.'
        )

    def test_service_model_pricing_and_gst_calculations(self):
        """Requirement 8: Service model fields and GST calculation methods."""
        service = self.active_service
        # 10000 * 18% = 1800
        self.assertEqual(service.gst_amount, Decimal('1800.00'))
        # 10000 + 1800 = 11800
        self.assertEqual(service.total_price, Decimal('11800.00'))
        self.assertEqual(service.total_price_in_paise, 1180000)

    def test_home_page_displays_only_active_services(self):
        """
        Requirement 10 & 11:
        In 'Service' Model add one checkbox field named 'Active' to make the service active/deactive.
        Such that, if the checkbox is ticked the service is visible in home page, else it won’t be visible.
        """
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

        # Active service MUST be visible on home page
        self.assertContains(response, 'Cloud Migration Standard')
        self.assertContains(response, 'Buy Now')

        # Inactive service MUST NOT be visible on home page
        self.assertNotContains(response, 'Legacy Server Maintenance')

    def test_buy_button_links_to_subscription_page(self):
        """Requirement 12: Create a 'Buy' button in home view navigating to subscription page."""
        response = self.client.get(reverse('home'))
        subscribe_url = reverse('subscribe', args=[self.active_service.id])
        self.assertContains(response, subscribe_url)

    def test_create_service_crud_operation(self):
        """Requirement 9a: Creating a service with form submission."""
        create_url = reverse('service_create')
        post_data = {
            'name': 'Cybersecurity Penetration Test',
            'package': 'Enterprise',
            'payment_terms': 'One-Time',
            'price': '25000.00',
            'tax_percentage': '18.00',
            'active': 'on',
            'description': 'Full scale VAPT security review.'
        }
        response = self.client.post(create_url, post_data, follow=True)
        self.assertEqual(response.status_code, 200)

        new_service = Service.objects.filter(name='Cybersecurity Penetration Test').first()
        self.assertIsNotNone(new_service)
        self.assertTrue(new_service.active)
        self.assertEqual(new_service.price, Decimal('25000.00'))
        self.assertEqual(new_service.total_price, Decimal('29500.00'))

    def test_single_service_view(self):
        """Requirement 9b: Single service view displaying all details and Update/Delete buttons."""
        detail_url = reverse('service_detail', args=[self.active_service.pk])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)

        self.assertContains(response, self.active_service.name)
        self.assertContains(response, 'Update')
        self.assertContains(response, 'Delete')
        self.assertContains(response, reverse('service_update', args=[self.active_service.pk]))
        self.assertContains(response, reverse('service_delete', args=[self.active_service.pk]))
        self.assertContains(response, reverse('subscribe', args=[self.active_service.pk]))

    def test_update_service_crud_operation(self):
        """Requirement 9c: Updating/editing the service."""
        update_url = reverse('service_update', args=[self.active_service.pk])
        post_data = {
            'name': 'Cloud Migration Standard - Updated',
            'package': 'Professional',
            'payment_terms': 'Quarterly',
            'price': '14000.00',
            'tax_percentage': '18.00',
            'active': 'on',
            'description': 'Updated scope and SLA.'
        }
        response = self.client.post(update_url, post_data, follow=True)
        self.assertEqual(response.status_code, 200)

        self.active_service.refresh_from_db()
        self.assertEqual(self.active_service.name, 'Cloud Migration Standard - Updated')
        self.assertEqual(self.active_service.package, 'Professional')
        self.assertEqual(self.active_service.price, Decimal('14000.00'))

    def test_delete_service_crud_operation(self):
        """Requirement 9d: Deleting the service."""
        delete_url = reverse('service_delete', args=[self.inactive_service.pk])
        response = self.client.post(delete_url, follow=True)
        self.assertEqual(response.status_code, 200)

        self.assertFalse(Service.objects.filter(pk=self.inactive_service.pk).exists())

    def test_service_list_view(self):
        """Requirement 9e: List view of the services with limited details."""
        list_url = reverse('service_list')
        response = self.client.get(list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.active_service.name)
        self.assertContains(response, self.inactive_service.name)
