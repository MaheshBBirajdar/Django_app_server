from django.db import models

# Create your models here.


class Attendance(models.Model):
    STATUS_PRESENT = "P"
    STATUS_ABSENT = "A"
    STATUS_LEAVE = "L"
    STATUS_CHOICES = [
        (STATUS_PRESENT, "Present"),
        (STATUS_ABSENT, "Absent"),
        (STATUS_LEAVE, "Leave"),
    ]

    student_class = models.ForeignKey(
        "classes.StudentClass", on_delete=models.CASCADE, related_name="attendances"
    )
    student = models.ForeignKey(
        "admissions.Student", on_delete=models.CASCADE, related_name="attendances"
    )
    date = models.DateField()
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=STATUS_ABSENT)
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "date")
        ordering = ["-date", "student__first_name", "student__last_name"]

    def __str__(self):
        return f"{self.student} - {self.date} - {self.get_status_display()}"

# --------------------------------------------------------------------------------------------------------------