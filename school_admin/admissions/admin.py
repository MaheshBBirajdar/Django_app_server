from django.contrib import admin
from .models import Student, Admission, FeeStructure, Payment

# Registering the new models

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """
    Admin interface for the Student model.
    Only shows core student info.
    """
    list_display = ['first_name', 'last_name', 'date_of_birth']
    search_fields = ['first_name', 'last_name']
    
    # You can also add a link to the Admission detail page from here
    def admission_link(self, obj):
        return f'<a href="/admin/admissions/admission/{obj.admission.id}/change/">View Admission</a>'
    admission_link.allow_tags = True
    admission_link.short_description = "Admission Details"
    
    list_display.append('admission_link')


@admin.register(Admission)
class AdmissionAdmin(admin.ModelAdmin):
    """
    Admin interface for the Admission model.
    This now contains all the fields related to the application.
    """
    list_display = [
        'application_no',
        'get_student_name',
        'get_student_class',
        'status',
        'admission_stage',
        'created_by',
        'created_at'
    ]
    list_filter = ['student_class__student_class', 'status', 'admission_stage']
    search_fields = ['application_no', 'student__first_name', 'student__last_name']
    raw_id_fields = ['student']  # Use a raw ID field for the student relationship

    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}"
    get_student_name.admin_order_field = 'student__first_name'
    get_student_name.short_description = 'Student Name'

    def get_student_class(self, obj):
        return obj.student_class.student_class
    get_student_class.admin_order_field = 'student_class__student_class'
    get_student_class.short_description = 'Class'


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    """
    Admin interface for the FeeStructure model.
    """
    list_display = ['student_class', 'admission_fees']
    list_editable = ['admission_fees']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """
    Admin interface for the Payment model.
    """
    list_display = ['student', 'amount', 'payment_date', 'payment_method']
    list_filter = ['payment_method']
















