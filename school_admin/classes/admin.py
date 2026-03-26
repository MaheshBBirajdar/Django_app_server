from django.contrib import admin
from .models import StudentClass


# Register your models here.


@admin.register(StudentClass)
class StudentClassAdmin(admin.ModelAdmin):
    """
    Admin interface for the StudentClass model.
    """
    list_display = ['name']
    search_fields = ['name']