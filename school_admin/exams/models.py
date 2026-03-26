from django.db import models
from django.conf import settings

# Create your models here.

class Exam(models.Model):
    student_class = models.ForeignKey('classes.StudentClass', on_delete=models.CASCADE, related_name='exams')
    title = models.CharField(max_length=200)   # e.g. "Term 1 - 2025"
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    is_published = models.BooleanField(default=False)  # whether schedule is visible to students
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date', 'title']

    def __str__(self):
        return f"{self.student_class.name} - {self.title}"


class ExamSchedule(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='schedules')
    subject = models.ForeignKey('subjects.Subject', on_delete=models.CASCADE)
    exam_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(blank=True, null=True)
    room = models.CharField(max_length=50, blank=True)          # e.g. "Room 101"
    max_marks = models.PositiveIntegerField(blank=True, null=True)
    instructions = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('exam', 'subject')   # only one schedule per subject per exam
        ordering = ['exam_date', 'start_time']

    def __str__(self):
        return f"{self.exam.title} | {self.subject.name} on {self.exam_date} {self.start_time}"