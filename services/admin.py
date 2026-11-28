from django.contrib import admin
from .models import Service

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        'name', 
        'package', 
        'payment_terms', 
        'price', 
        'tax_percentage', 
        'active', 
        'created_at'
    )
    list_filter = ('active', 'package', 'payment_terms', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('active',)
    readonly_fields = ('created_at', 'updated_at')
