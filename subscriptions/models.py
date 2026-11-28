from django.db import models
from django.contrib.auth.models import User
from services.models import Service

class Subscription(models.Model):
    """
    Model storing service subscriptions, billing address, net price with GST,
    and Razorpay payment & transaction details.
    """
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Success', 'Success'),
        ('Failed', 'Failed'),
    ]

    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='subscriptions',
        verbose_name="Customer User"
    )
    service = models.ForeignKey(
        Service, 
        on_delete=models.CASCADE, 
        related_name='subscriptions',
        verbose_name="Subscribed Service"
    )
    
    # Billing & Address details
    billing_name = models.CharField(max_length=150, verbose_name="Full Name")
    billing_email = models.EmailField(verbose_name="Email Address")
    billing_phone = models.CharField(max_length=20, verbose_name="Phone Number")
    billing_address = models.TextField(verbose_name="Billing Address")
    city = models.CharField(max_length=100, blank=True, verbose_name="City")
    state = models.CharField(max_length=100, blank=True, verbose_name="State")
    pincode = models.CharField(max_length=20, blank=True, verbose_name="PIN / Postal Code")
    
    # Financials & GST calculation
    net_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Net Price (INR)"
    )
    gst_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        verbose_name="GST Rate (%)"
    )
    gst_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="GST Amount (INR)"
    )
    total_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Total Amount (INR)"
    )

    # Razorpay Transaction details
    razorpay_order_id = models.CharField(
        max_length=100, 
        blank=True, 
        null=True, 
        unique=True,
        verbose_name="Razorpay Order ID"
    )
    razorpay_payment_id = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Razorpay Payment ID"
    )
    razorpay_signature = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        verbose_name="Razorpay Signature"
    )
    payment_status = models.CharField(
        max_length=50, 
        choices=STATUS_CHOICES, 
        default='Pending',
        verbose_name="Payment Status"
    )
    transaction_details = models.JSONField(
        blank=True, 
        null=True, 
        verbose_name="Transaction Payload / Response"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Subscription'
        verbose_name_plural = 'Subscriptions'

    def __str__(self):
        return f"Subscription #{self.id} - {self.service.name} by {self.user.username} ({self.payment_status})"
