from django.contrib import admin
from .models import Subscription

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'service',
        'user',
        'billing_name',
        'total_amount',
        'payment_status',
        'razorpay_payment_id',
        'created_at'
    )
    list_filter = ('payment_status', 'created_at', 'service')
    search_fields = (
        'billing_name', 
        'billing_email', 
        'razorpay_order_id', 
        'razorpay_payment_id', 
        'user__username', 
        'service__name'
    )
    readonly_fields = (
        'created_at', 
        'updated_at', 
        'razorpay_order_id', 
        'razorpay_payment_id', 
        'razorpay_signature', 
        'transaction_details'
    )
