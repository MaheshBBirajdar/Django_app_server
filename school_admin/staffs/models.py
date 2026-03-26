from django.db import models
from admissions.utils import staff_photo_path, staff_documents
from django.contrib.auth.models import User
from admissions.models import StudentClass
from django.utils.timezone import now
from django.core.validators import MinValueValidator

# Create your models here.


class Staff(models.Model):
    ROLE_CHOICES = [
        ('TEACHER', 'Teacher'),
        ('ASSISTANT', 'Assistant'),
        ('ADMIN', 'Admin Staff'),
        ('SPORTS', 'Sports'),
    ]
    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]
    QUALIFICATION_CHOICES = [
        ("BA", "B.A. (Bachelor of Arts)"),
        ("BSC", "B.Sc. (Bachelor of Science)"),
        ("BCOM", "B.Com (Bachelor of Commerce)"),
        ("BED", "B.Ed (Bachelor of Education)"),
        ("MA", "M.A. (Master of Arts)"),
        ("MSC", "M.Sc. (Master of Science)"),
        ("MCOM", "M.Com (Master of Commerce)"),
        ("MED", "M.Ed (Master of Education)"),
        ("PHD", "Ph.D. (Doctorate)"),
        ("OTHER", "Other"),
    ]

    # Demographic fields
    staff_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    staff_class = models.ForeignKey(StudentClass, on_delete=models.SET_NULL, null=True, blank=True)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='TEACHER')
    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    photo = models.ImageField(upload_to=staff_photo_path, blank=True, null=True)

    # Professional fields
    qualification = models.CharField(max_length=20, choices=QUALIFICATION_CHOICES, null=True, blank=True)
    years_of_experience = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0.0)])
    previous_employer = models.CharField(max_length=255, null=True, blank=True)
    date_of_joining = models.DateField(default=now)
    experience_letter = models.FileField(upload_to=staff_documents, blank=True, null=True)

    # System fields 
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.staff_class})"


# --------------------------------------------------------------------------------------------------------------