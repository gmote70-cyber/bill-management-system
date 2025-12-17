from django import forms
from .models import Bill

class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['attribute', 'item', 'department', 'amount', 'user_name', 'designation']
