from django.db import models
from django.utils import timezone

# Create your models here.


class Festival(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    date = models.DateField()

    def __str__(self):
        return self.name
    
# --------------------------------------------------------------------------------------------------------------

class Holiday(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    date = models.DateField()

    def __str__(self):
        return self.name
    
# --------------------------------------------------------------------------------------------------------------

class Activity(models.Model):
    name = models.CharField(max_length=200)
    activity_type = models.CharField(max_length=50, 
        choices=[
            ('Drawing & Painting', 'Drawing & Painting'),
            ('Singing & Music Competitions', 'Singing & Music Competitions'),
            ('Dance Competitions', 'Dance Competitions'),
            ('Quiz Competitions', 'Quiz Competitions'),
            ('Drama & Skits', 'Drama & Skits'),
            ('Science Exhibition', 'Science Exhibition'),
            ('Craft Workshops', 'Craft Workshops'),
            ('Storytelling', 'Storytelling'),
            ('Sports Competitions', 'Sports Competitions'),
            ('Tree Plantation Drive', 'Tree Plantation Drive'),
            ('Social Service Activities', 'Social Service Activities'),
        ]
    )
    is_competitive = models.BooleanField(default=False)
    conduct_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

# --------------------------------------------------------------------------------------------------------------

class Participation(models.Model):
    student = models.ForeignKey(
        'admissions.Student',  
        on_delete=models.CASCADE,
        related_name='participations'
    )
    activity = models.ForeignKey(
        'Activity',
        on_delete=models.CASCADE,
        related_name='participants'
    )
    registration_date = models.DateField(default=timezone.now)
    status = models.CharField(
        max_length=20,
        choices=[
            ('Registered', 'Registered'),
            ('Attended', 'Attended'),
            ('Cancelled', 'Cancelled'),
        ],
        default='Registered'
    )
    remarks = models.TextField(blank=True)

    class Meta:
        unique_together = ('student', 'activity',)
        verbose_name = "Participation"
        verbose_name_plural = "Participations"

    def __str__(self):
        return f"{self.student} participated in {self.activity.name}"

    
# --------------------------------------------------------------------------------------------------------------