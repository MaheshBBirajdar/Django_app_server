from django import forms
from .models import Enquiry

class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ['name', 'email', 'phone', 'enquiry_type', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
        }