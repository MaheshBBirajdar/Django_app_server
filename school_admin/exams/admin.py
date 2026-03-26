from django.contrib import admin
from .models import Exam, ExamSchedule

# Register your models here.

class ExamScheduleInline(admin.TabularInline):
    model = ExamSchedule
    extra = 1
    show_change_link = True


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'student_class', 'start_date', 'end_date', 'is_published', 'created_by')
    list_filter = ('student_class', 'is_published')
    search_fields = ('title', 'student_class__name')
    inlines = [ExamScheduleInline]


@admin.register(ExamSchedule)
class ExamScheduleAdmin(admin.ModelAdmin):
    list_display = ('exam', 'subject', 'exam_date', 'start_time', 'end_time', 'room')
    list_filter = ('exam__student_class', 'exam_date')
    search_fields = ('subject__name', 'room')
