from django.contrib import admin
from .models import Staff

# Register your models here.


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = [
        'first_name', 'last_name', 'staff_class', 'role',
        'phone_number', 'qualification', 'years_of_experience',
        'date_of_joining', 'created_at'
    ]
    list_filter = ['staff_class', 'role', 'qualification']
    search_fields = [
        'first_name', 'last_name', 'phone_number',
        'role', 'qualification', 'previous_employer'
    ]
