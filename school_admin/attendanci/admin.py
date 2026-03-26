from django.contrib import admin
from .models import Attendance

# Register your models here.

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("date", "student", "student_class", "status")
    list_filter = ("student_class", "date", "status")
    search_fields = ("student__first_name", "student__last_name")
