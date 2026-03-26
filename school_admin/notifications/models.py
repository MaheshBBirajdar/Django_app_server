from django.db import models
from admissions.models import Admission

# Create your models here.
class NotificationLog(models.Model):
    """
    Logs email and other notifications sent for an Admission record.
    """
    STATUS_CHOICES = [
        ('SENT', 'Sent'),
        ('FAILED', 'Failed'),
        ('QUEUED', 'Queued'),
    ]
    
    admission = models.ForeignKey(Admission, on_delete=models.CASCADE, related_name='notification_logs')
    recipient_email = models.EmailField(blank=True, null=True)
    subject = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='QUEUED')
    sent_at = models.DateTimeField(auto_now_add=True)
    error_message = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"[{self.status}] Email for {self.admission.application_no} to {self.recipient_email}"
    

class EmailGroup(models.Model):
    """
    Stores parent emails after admission approval.
    """
    student_name = models.CharField(max_length=200)
    student_class = models.CharField(max_length=100)
    email = models.EmailField()

    def __str__(self):
        return f"{self.student_name} - {self.email}"


class ContactGroup(models.Model):
    """
    Stores parent contact numbers after admission approval.
    """
    student_name = models.CharField(max_length=200)
    student_class = models.CharField(max_length=100)
    contact_number1 = models.CharField(max_length=15)
    contact_number2 = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        contacts = self.contact_number1
        if self.contact_number2:
            contacts += f", {self.contact_number2}"
        return f"{self.student_name} - {contacts}"


class StaffEmailGroup(models.Model):
    """
    Stores staff emails for communication.
    """
    staff_name = models.CharField(max_length=200)
    staff_class = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField()

    def __str__(self):
        return f"{self.staff_name} - {self.email}"


class StaffContactGroup(models.Model):
    """
    Stores staff contact numbers for communication.
    """
    staff_name = models.CharField(max_length=200)
    staff_class = models.CharField(max_length=100, blank=True, null=True)
    contact_number = models.CharField(max_length=15)

    def __str__(self):
        return f"{self.staff_name} - {self.contact_number}"
