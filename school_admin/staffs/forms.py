from django import forms
from .models import Staff

class StaffForm(forms.ModelForm):
    class Meta:
        model = Staff
        fields = [
            'staff_id', 'first_name', 'last_name', 'gender', 'date_of_birth', 'address', 'role', 'staff_class',
            'email', 'phone_number', 'photo', 'qualification', 'years_of_experience', 'previous_employer', 'date_of_joining', 'experience_letter'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'date_of_joining': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optional: placeholder for staff_id auto increment
        last_staff = Staff.objects.order_by('-id').first()
        if last_staff:
            last_no = int(last_staff.staff_id.replace("S", "")) if last_staff.staff_id.startswith("S") else 0
            next_id = f"S{last_no + 1:03d}"
        else:
            next_id = "S001"
        self.fields['staff_id'].initial = next_id
        self.fields['staff_id'].widget.attrs['placeholder'] = next_id

# --------------------------------------------------------------------------------------------------------------