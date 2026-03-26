from django import forms
from .models import  Subject, Syllabus
from admissions.models import StudentClass

# ---------------------------------------------------------------------------------------------------------------

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['student_class', 'name']

    def clean(self):
        cleaned = super().clean()
        student_class = cleaned.get('student_class')
        name = cleaned.get('name')
        if student_class and name:
            if Subject.objects.filter(student_class=student_class, name__iexact=name.strip()).exists():
                raise forms.ValidationError(f"Subject '{name}' already exists for {student_class.name}.")
        return cleaned

# ---------------------------------------------------------------------------------------------------------------

class SyllabusForm(forms.ModelForm):
    # helper field for filtering subjects (not saved to Syllabus)
    student_class = forms.ModelChoiceField(queryset=StudentClass.objects.all(), required=False, label="Class")
    # subject is a model field but we will restrict its queryset dynamically
    subject = forms.ModelChoiceField(queryset=Subject.objects.none(), label="Subject")

    effective_from = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    effective_to = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)

    class Meta:
        model = Syllabus
        fields = ['subject', 'title', 'description', 'file', 'effective_from', 'effective_to', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Enter description (if any)', 'style': 'resize: vertical;'}),
        }

    def __init__(self, *args, **kwargs):
        # allow passing initial_class or initial_subject from view
        initial_class = kwargs.pop('initial_class', None)
        initial_subject = kwargs.pop('initial_subject', None)
        super().__init__(*args, **kwargs)

        # populate student_class choices
        self.fields['student_class'].queryset = StudentClass.objects.all().order_by('name')

        # default empty subject list
        self.fields['subject'].queryset = Subject.objects.none()

        # priority: POST data (form submitted when selecting class), then instance (editing), then initial arg
        data = self.data or None
        if data and data.get('student_class'):
            try:
                cls_id = int(data.get('student_class'))
                self.fields['subject'].queryset = Subject.objects.filter(student_class_id=cls_id).order_by('name')
            except (ValueError, TypeError):
                pass
        elif self.instance and self.instance.pk:
            # editing existing syllabus: set class field + subject queryset
            subj = self.instance.subject
            self.fields['student_class'].initial = subj.student_class
            self.fields['subject'].queryset = Subject.objects.filter(student_class=subj.student_class).order_by('name')
        elif initial_class:
            self.fields['student_class'].initial = initial_class
            self.fields['subject'].queryset = Subject.objects.filter(student_class_id=initial_class).order_by('name')
        if initial_subject:
            self.fields['subject'].initial = initial_subject

# ---------------------------------------------------------------------------------------------------------------