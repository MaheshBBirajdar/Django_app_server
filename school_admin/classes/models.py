from django.db import models

# Create your models here.


class StudentClass(models.Model):
    name = models.CharField(max_length=20, unique=True)
    # You can add other class-related fields here if needed.

    def __str__(self):
        return self.name
    
# --------------------------------------------------------------------------------------------------------------