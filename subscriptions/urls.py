from django.urls import path
from . import views

urlpatterns = [
    path('services/<int:service_id>/subscribe/', views.subscribe_view, name='subscribe'),
    path('payment/callback/', views.payment_callback_view, name='payment_callback'),
    path('payment/success/<int:subscription_id>/', views.payment_success_view, name='payment_success'),
    path('payment/failed/<int:subscription_id>/', views.payment_failed_view, name='payment_failed'),
    path('my-subscriptions/', views.my_subscriptions_view, name='my_subscriptions'),
]
