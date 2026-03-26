from django import forms
from .models import PicnicPhoto


class PicnicPhotoForm(forms.ModelForm):
    class Meta:
        model = PicnicPhoto
        fields = ['title', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter photo title (optional)'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            })
        }

# ---------------------------------------------------------------------------------------------------------------