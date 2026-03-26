# forms.py
from django import forms
from .models import Exam, ExamSchedule
from django.forms import inlineformset_factory


class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'description', 'start_date', 'end_date', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Term 1 Examination 2025'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief description of the exam (optional)'
            }),
            'start_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'end_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'title': 'Exam Title',
            'description': 'Description',
            'start_date': 'Start Date',
            'end_date': 'End Date',
            'is_published': 'Publish this exam (make visible to students)'
        }


class ExamScheduleForm(forms.ModelForm):
    class Meta:
        model = ExamSchedule
        fields = ['subject', 'exam_date', 'start_time', 'end_time', 'room', 'max_marks', 'instructions']
        widgets = {
            'subject': forms.Select(attrs={
                'class': 'form-control'
            }),
            'exam_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'start_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),
            'end_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),
            'room': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Room 101'
            }),
            'max_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': 'e.g., 100'
            }),
            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Special instructions (optional)'
            })
        }
    
    def __init__(self, *args, **kwargs):
        student_class = kwargs.pop('student_class', None)
        super().__init__(*args, **kwargs)
        
        # Restrict subjects to only those belonging to the current class
        if student_class:
            from subjects.models import Subject
            self.fields['subject'].queryset = Subject.objects.filter(
                student_class=student_class
            ).order_by('name')


# Custom formset factory that injects student_class into each form
def get_exam_schedule_formset(student_class, instance=None, data=None, initial_extra=0):
    """
    Returns an inline formset for ExamSchedule.
    
    :param student_class: The StudentClass object to filter subjects.
    :param instance: The Exam instance (for edit).
    :param data: The POST data.
    :param initial_extra: Number of extra blank forms to show (use a high number for create).
    """
    FormSet = inlineformset_factory(
        Exam,
        ExamSchedule,
        form=ExamScheduleForm,
        extra=0, 
        can_delete=True,
    )
    
    if instance is None and data is None:
        from subjects.models import Subject
        subject_count = Subject.objects.filter(student_class=student_class).count()
        FormSet = inlineformset_factory(
            Exam,
            ExamSchedule,
            form=ExamScheduleForm,
            extra=subject_count if subject_count > 0 else 1, # Always show at least 1
            can_delete=True,
        )

    return FormSet(
        data=data,
        instance=instance,
        form_kwargs={'student_class': student_class}
    )