from django.contrib import admin
from .models import Subject, Syllabus


# Register your models here.


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'student_class')
    list_filter = ('student_class',)
    search_fields = ('name',)


@admin.register(Syllabus)
class SyllabusAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'created_by', 'effective_from', 'effective_to', 'is_active', 'created_at')
    list_filter = ('is_active', 'subject__student_class')
    search_fields = ('title', 'subject__name', 'subject__student_class__name')