from django.db import models


class Enquiry(models.Model):
    ENQUIRY_TYPE_CHOICES = [
        ('ADMISSION', 'Admission'),
        ('COURSE', 'Course'),
        ('GENERAL', 'General'),
        ('OTHER', 'Other'),
    ]
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    enquiry_type = models.CharField(max_length=20, choices=ENQUIRY_TYPE_CHOICES, default='GENERAL')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=[('NEW', 'New'), ('RESPONDED', 'Responded'), ('CLOSED', 'Closed')], default='NEW')
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    response = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.enquiry_type})"