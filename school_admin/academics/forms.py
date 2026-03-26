from django import forms
from .models import Festival, Holiday, Activity, Participation


class FestivalForm(forms.ModelForm):
    class Meta:
        model = Festival
        fields = ['name', 'date', 'description']

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),

            'description': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Enter description (if any)',
                    'class': 'form-control',
                    'style': 'resize: vertical;',
                }
            ),
        }

# --------------------------------------------------------------------------------------------------------------

class HolidayForm(forms.ModelForm):
    class Meta:
        model = Holiday
        fields = ['name', 'date', 'description']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),

            'description': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Enter remdescriptionarks (if any)',
                    'class': 'form-control',
                    'style': 'resize: vertical;',
                }
            ),
        }

# --------------------------------------------------------------------------------------------------------------

class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = ['name', 'activity_type', 'is_competitive', 'conduct_date', 'description']
        widgets = {
            'conduct_date': forms.DateInput(attrs={'type': 'date'}),

            'description': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Enter description (if any)',
                    'class': 'form-control',
                    'style': 'resize: vertical;',
                }
            ),
        }

# ---------------------------------------------------------------------------------------------------------------

class ParticipationForm(forms.ModelForm):
    class Meta:
        model = Participation
        fields = ['student', 'activity', 'registration_date', 'status', 'remarks']
        widgets = {
            'registration_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Enter remarks (if any)',
                    'class': 'form-control',
                    'style': 'resize: vertical;',
                }
            ),
        }

# ---------------------------------------------------------------------------------------------------------------