from django import forms
from .models import Service

class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = [
            'name', 
            'package', 
            'payment_terms', 
            'price', 
            'tax_percentage', 
            'active', 
            'image', 
            'description'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Cloud Infrastructure Setup'
            }),
            'package': forms.Select(attrs={
                'class': 'form-select'
            }),
            'payment_terms': forms.Select(attrs={
                'class': 'form-select'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'tax_percentage': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '18.00',
                'step': '0.01'
            }),
            'active': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'role': 'switch'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Provide full service overview, inclusions, SLAs, etc.'
            }),
        }

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price <= 0:
            raise forms.ValidationError("Price must be greater than zero.")
        return price

    def clean_tax_percentage(self):
        tax = self.cleaned_data.get('tax_percentage')
        if tax is not None and (tax < 0 or tax > 100):
            raise forms.ValidationError("Tax percentage must be between 0 and 100.")
        return tax
