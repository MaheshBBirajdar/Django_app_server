from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum
from .utils import student_photo_path, admission_document_path
from django.utils import timezone
from classes.models import StudentClass

# --------------------------------------------------------------------------------------------------------------

class Student(models.Model):
    """
    Core student information.
    """
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    photo = models.ImageField(upload_to=student_photo_path, blank=True, null=True)

    # photo verification status
    photo_verified = models.BooleanField(default=False)
    photo_rejected = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

# --------------------------------------------------------------------------------------------------------------
   
class FeeStructure(models.Model):
    """
    Defines the fee for each class.
    """
    student_class = models.OneToOneField(StudentClass, on_delete=models.CASCADE, related_name='fee_structure')
    admission_fees = models.DecimalField(max_digits=10, decimal_places=2, default=25000)
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.student_class.name}"

# --------------------------------------------------------------------------------------------------------------

class Admission(models.Model):
    """
    Handles the admission application process for a student.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('CANCELLED', 'Cancelled'),
    ]
    ADMISSION_STAGE_CHOICES = [
        ('APPLIED', 'Applied'),
        ('INTERVIEW', 'Interview'),
        ('DOCUMENT_VERIFICATION', 'Document Verification'),
        ('ADMITTED', 'Admitted'),
    ]
    RELATIONSHIP = [
        ('Father', 'Father'),
        ('Mother', 'Mother'),
        ('Guardian', 'Guardian'),
    ]
    REFUND_CHOICES = [
            ('NONE', 'None'),
            ('INITIATED', 'Refund Initiated'),
            ('REFUNDED', 'Refunded'),
        ]

    # Links to the Student and Fee Structure
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name='admission')
    student_class = models.ForeignKey(FeeStructure, on_delete=models.SET_NULL, null=True, related_name='admissions')

    # Admission Details
    application_no = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    admission_stage = models.CharField(max_length=50, choices=ADMISSION_STAGE_CHOICES, default='APPLIED')
    applied_date = models.DateField(default=timezone.now)
    admission_date = models.DateField(null=True, blank=True)
    cancelled_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cancelled_admissions')

    # Parent/Guardian Info
    parent_name = models.CharField(max_length=200)
    relation_to_student = models.CharField(max_length=50, choices=RELATIONSHIP, default="Father")
    phone_number = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, blank=True, null=True)
    parent_email = models.EmailField(blank=True, null=True)
    address = models.TextField()

    # Documents
    birth_certificate = models.FileField(upload_to=admission_document_path, blank=True, null=True)
    government_id = models.FileField(upload_to=admission_document_path, blank=True, null=True)
    transfer_certificate = models.FileField(upload_to=admission_document_path, blank=True, null=True)
    
    # Document Verified Status
    birth_certificate_verified = models.BooleanField(default=False)
    government_id_verified = models.BooleanField(default=False)
    transfer_certificate_verified = models.BooleanField(default=False)

    # Document Rejected Status
    birth_certificate_rejected = models.BooleanField(default=False)
    government_id_rejected = models.BooleanField(default=False)
    transfer_certificate_rejected = models.BooleanField(default=False)

    # System Tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    remarks = models.TextField(blank=True, null=True)

    # Refund fields
    refund_status = models.CharField(max_length=20, choices=REFUND_CHOICES, default='NONE')
    refund_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Admission for {self.student.first_name} {self.student.last_name}"
    
    @property
    def cancelled_by_admin(self):
        return self.cancelled_by and self.cancelled_by.is_superuser

    @property
    def payment_done(self):
        total = self.student.payments.aggregate(total=Sum('amount'))['total']
        return total or 0

    @property
    def remaining_fee(self):
        if self.student_class:
            return self.student_class.admission_fees - self.payment_done
        return 0

    @property
    def payment_status(self):
        # Refund status overrides payment status
        if self.refund_status == "INITIATED":
            return "Refund Initiated"
        elif self.refund_status == "REFUNDED":
            return "Refunded"
        if self.student_class:
            if self.payment_done >= self.student_class.admission_fees:
                return "Paid"
            elif self.payment_done > 0:
                return "Partial"
        return "Unpaid"
    
    @property
    def is_refund_eligible(self):
        return self.status == "CANCELLED" and self.payment_done > 0 and self.refund_status == "NONE"

    @property
    def is_refund_initiated(self):
        return self.refund_status == "INITIATED"

    @property
    def is_refunded(self):
        return self.refund_status == "REFUNDED"

# --------------------------------------------------------------------------------------------------------------

class Payment(models.Model):
    # This model remains unchanged.
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(default=timezone.now)
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('CARD', 'Card'),
        ('ONLINE', 'Online'),
        ('UPI', 'UPI'),
        ('OTHER', 'Other'),
    ]
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='CASH')

# --------------------------------------------------------------------------------------------------------------

class Refund(models.Model):
    admission = models.ForeignKey(Admission, on_delete=models.CASCADE, related_name='refunds')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    refund_date = models.DateField(default=timezone.now)

    REFUND_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('CARD', 'Card'),
        ('ONLINE', 'Online'),
        ('UPI', 'UPI'),
        ('OTHER', 'Other'),
    ]
    refund_method = models.CharField(max_length=20, choices=REFUND_METHOD_CHOICES, default='CASH')

    status = models.CharField(
        max_length=20,
        choices=[
            ('INITIATED', 'Initiated'),
            ('COMPLETED', 'Completed'),
        ],
        default='INITIATED'
    )

    completed_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Refund ₹{self.amount} for {self.admission}"













