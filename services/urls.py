from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('services/', views.service_list_view, name='service_list'),
    path('services/create/', views.service_create_view, name='service_create'),
    path('services/<int:pk>/', views.service_detail_view, name='service_detail'),
    path('services/<int:pk>/update/', views.service_update_view, name='service_update'),
    path('services/<int:pk>/delete/', views.service_delete_view, name='service_delete'),
]
