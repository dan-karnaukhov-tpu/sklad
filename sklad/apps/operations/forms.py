from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from ..products.models import Product
from .models import Operation

User = get_user_model()


class PlacementCheckForm(forms.Form):
    product = forms.ModelChoiceField(
        label='Товар',
        queryset=Product.objects.all().order_by('name'),
    )

    quantity = forms.IntegerField(
        label='Количество',
        min_value=1,
    )


class ArrivalForm(forms.ModelForm):
    class Meta:
        model = Operation
        fields = ('product', 'quantity', 'batch_number', 'notes')
        widgets = {'notes': forms.Textarea(attrs={'rows': 3})}


class ShipmentForm(forms.ModelForm):
    class Meta:
        model = Operation
        fields = ('product', 'quantity', 'notes')
        widgets = {'notes': forms.Textarea(attrs={'rows': 3})}
