from django import forms
from .models import StudentClass

class StudentClassForm(forms.ModelForm):
    class Meta:
        model = StudentClass
        fields = ['name']

# --------------------------------------------------------------------------------------------------------------