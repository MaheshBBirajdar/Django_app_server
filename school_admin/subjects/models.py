from django.db import models
from django.utils import timezone
from django.conf import settings
from admissions.models import StudentClass


# Create your models here.


class Subject(models.Model):
    name = models.CharField(max_length=100)
    student_class = models.ForeignKey(StudentClass, on_delete=models.CASCADE, related_name="subjects")

    class Meta:
        unique_together = ('student_class', 'name')
        ordering = ['student_class__name', 'name']

    def __str__(self):
        return f"{self.name}"

# --------------------------------------------------------------------------------------------------------------

class Syllabus(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="syllabi")
    title = models.CharField(max_length=200)  # e.g., "Term 1", "2025-2026 Syllabus"
    description = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to="syllabus_files/", blank=True, null=True)
    effective_from = models.DateField()
    effective_to = models.DateField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject.name} - {self.title}"

    @property
    def currently_active(self):
        today = timezone.now().date()
        return (self.effective_from <= today) and (self.effective_to is None or today <= self.effective_to)

# --------------------------------------------------------------------------------------------------------------