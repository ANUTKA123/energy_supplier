from django import forms
from .models import Consumer, Consumption, Payment
from django.utils import timezone


class ConsumerForm(forms.ModelForm):
    """Форма для создания и редактирования потребителя."""
    
    class Meta:
        model = Consumer
        fields = (
            'consumer_type', 'first_name', 'last_name', 'middle_name',
            'company_name', 'inn', 'phone', 'email', 'address'
        )
        widgets = {
            'consumer_type': forms.Select(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'inn': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ConsumptionForm(forms.ModelForm):
    """Форма для создания записи о потреблении."""
    
    class Meta:
        model = Consumption
        fields = (
            'period_start', 'period_end', 'previous_meter_reading',
            'meter_reading', 'kwh_consumed', 'notes'
        )
        widgets = {
            'period_start': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'period_end': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'previous_meter_reading': forms.NumberInput(attrs={'class': 'form-control'}),
            'meter_reading': forms.NumberInput(attrs={'class': 'form-control'}),
            'kwh_consumed': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PaymentForm(forms.ModelForm):
    """Форма для создания и редактирования платежа."""
    
    class Meta:
        model = Payment
        fields = (
            'amount', 'due_date', 'payment_date', 'payment_method',
            'payment_reference', 'notes'
        )
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'payment_method': forms.Select(attrs={'class': 'form-control'}),
            'payment_reference': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

