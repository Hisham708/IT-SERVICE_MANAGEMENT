from django.db import models
from django.urls import reverse
from decimal import Decimal

class Service(models.Model):
    """
    Model representing an IT Service offered on the platform.
    Requirements from Task PDF:
    - Service Name
    - Payment Terms
    - Service Price
    - Service Package
    - Service Tax
    - Service Image
    - Active (Checkbox: if ticked, visible on home page, else not visible)
    """
    PAYMENT_TERMS_CHOICES = [
        ('Monthly', 'Monthly'),
        ('Quarterly', 'Quarterly'),
        ('Half-Yearly', 'Half-Yearly'),
        ('Annually', 'Annually'),
        ('One-Time', 'One-Time'),
    ]

    PACKAGE_CHOICES = [
        ('Starter', 'Starter'),
        ('Basic', 'Basic'),
        ('Standard', 'Standard'),
        ('Professional', 'Professional'),
        ('Premium', 'Premium'),
        ('Enterprise', 'Enterprise'),
    ]

    name = models.CharField(
        max_length=200, 
        verbose_name="Service Name",
        help_text="Name of the IT service"
    )
    payment_terms = models.CharField(
        max_length=50, 
        choices=PAYMENT_TERMS_CHOICES, 
        default='Monthly',
        verbose_name="Payment Terms",
        help_text="Billing frequency or payment terms"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Service Price (INR)",
        help_text="Base/Net price in INR (before tax)"
    )
    package = models.CharField(
        max_length=50, 
        choices=PACKAGE_CHOICES, 
        default='Standard',
        verbose_name="Service Package",
        help_text="Service tier or package level"
    )
    tax_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('18.00'),
        verbose_name="Service Tax (GST %)",
        help_text="GST / Tax percentage (e.g. 18.00)"
    )
    image = models.ImageField(
        upload_to='services/', 
        blank=True, 
        null=True, 
        verbose_name="Service Image",
        help_text="Promotional or descriptive image for the service"
    )
    active = models.BooleanField(
        default=True, 
        verbose_name="Active",
        help_text="If checked, the service is visible on the Home page; otherwise hidden from Home view"
    )
    description = models.TextField(
        blank=True, 
        verbose_name="Description",
        help_text="Detailed information about the service deliverables"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Service'
        verbose_name_plural = 'Services'

    def __str__(self):
        return f"{self.name} - {self.package} (₹{self.price})"

    def get_absolute_url(self):
        return reverse('service_detail', kwargs={'pk': self.pk})

    @property
    def gst_amount(self):
        """Calculates GST amount based on base price and tax percentage."""
        return round((Decimal(self.price) * Decimal(self.tax_percentage)) / Decimal('100.00'), 2)

    @property
    def total_price(self):
        """Calculates net price + GST."""
        return round(Decimal(self.price) + self.gst_amount, 2)

    @property
    def total_price_in_paise(self):
        """Total price in paise for Razorpay integration."""
        return int(self.total_price * 100)
