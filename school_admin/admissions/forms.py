from django import forms
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student, Payment, Admission, FeeStructure, Refund


ROLE_CHOICES = [
    ('superuser', 'Superuser'),
    ('adminuser', 'Admin User'),
    ('staff', 'Staff'),
    ('student', 'Student'),
]

class RegisterForm(UserCreationForm):
    email = forms.EmailField()
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'password1', 'password2']


# -----------------------------------------------------------------------------------------------------------------------------

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['first_name', 'last_name', 'date_of_birth', 'photo']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

# --------------------------------------------------------------------------------------------------------------

class AdmissionForm(forms.ModelForm):
    student_class = forms.ModelChoiceField(
        queryset=FeeStructure.objects.all(),
        label="Select Class",
        empty_label="-- Select Class --",
    )

    class Meta:
        model = Admission
        fields = [
            'application_no',
            'student_class',
            'parent_name',
            'relation_to_student',
            'phone_number',
            'alternate_phone',
            'parent_email',
            'address',
            'birth_certificate',
            'government_id',
            'transfer_certificate',
            'remarks',
        ]
        widgets = {
            'address': forms.Textarea(
                attrs={
                    'rows': 2,                   # smaller height
                    'placeholder': 'Enter full address',
                    'class': 'form-control',
                    'style': 'resize: vertical;', # user can stretch
                }
            ),
            'remarks': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Enter remarks (if any)',
                    'class': 'form-control',
                    'style': 'resize: vertical;',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Auto-generate the next application number
        last_admission = Admission.objects.order_by('-id').first()
        if last_admission and last_admission.application_no.startswith("APP"):
            try:
                last_no = int(last_admission.application_no.replace("APP", ""))
                next_no = f"APP{last_no + 1:04d}"
            except (ValueError, TypeError):
                next_no = "APP0001"
        else:
            next_no = "APP0001"

        self.fields['application_no'].initial = next_no
        self.fields['application_no'].widget.attrs['placeholder'] = next_no

# --------------------------------------------------------------------------------------------------------------

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_date', 'payment_method']
        widgets = {
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.student = kwargs.pop('student', None)
        super().__init__(*args, **kwargs)
        if self.student and hasattr(self.student, 'admission'):
            remaining_fee = self.student.admission.remaining_fee
            self.fields['amount'].initial = remaining_fee
            self.fields['amount'].widget.attrs['placeholder'] = f"Remaining: {remaining_fee}"

    def clean(self):
        cleaned_data = super().clean()
        amount = cleaned_data.get('amount')
        
        if self.student:
            # CORRECTED: Access payments via the student object using the 'payments' related_name
            if self.student.payments.count() >= 3:
                raise forms.ValidationError("Maximum 3 instalments allowed.")
            
            if hasattr(self.student, 'admission'):
                admission = self.student.admission

                if amount is not None:
                    # Each instalment min 5k
                    if amount < 5000:
                        self.add_error('amount', "Each instalment must be at least 5,000.")
                    
                    # Don't allow overpayment
                    if amount > admission.remaining_fee:
                        self.add_error('amount', f"Amount exceeds remaining fee ({admission.remaining_fee}).")
        
        return cleaned_data
    
# --------------------------------------------------------------------------------------------------------------

class FeeStructureForm(forms.ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['student_class', 'admission_fees', 'remarks']

        widgets = {
            'remarks': forms.Textarea(
                attrs={
                    'rows': 2,
                    'placeholder': 'Enter remarks (if any)',
                    'class': 'form-control',
                    'style': 'resize: vertical;',
                }
            ),
        }

# -----------------------------------------------------------------------------------------------------------------------------

class RefundForm(forms.ModelForm):
    class Meta:
        model = Refund
        fields = ['amount', 'refund_date', 'refund_method']
        widgets = {
            'refund_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        self.admission = kwargs.pop('admission', None)
        super().__init__(*args, **kwargs)

        # ✅ Set initial values if admission passed
        if self.admission:
            self.fields['amount'].initial = self.admission.payment_done
            self.fields['refund_date'].initial = timezone.now().date()
            self.fields['amount'].widget.attrs['placeholder'] = f"Max: {self.admission.payment_done}"

        # ✅ Mark as non-required since these are readonly/display-only in the template
        self.fields['amount'].required = False
        self.fields['refund_date'].required = False

    def clean(self):
        cleaned_data = super().clean()
        amount = cleaned_data.get('amount')

        if self.admission:
            # If user didn’t submit amount (readonly), fallback
            if amount is None:
                cleaned_data['amount'] = self.admission.payment_done
            else:
                # Validate manually entered (if form changed in future)
                if amount > self.admission.payment_done:
                    self.add_error('amount', f"Cannot refund more than paid ({self.admission.payment_done}).")
                if amount <= 0:
                    self.add_error('amount', "Refund amount must be positive.")

        return cleaned_data










