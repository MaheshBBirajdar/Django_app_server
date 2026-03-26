from django.db import models
from admissions.utils import picnic_photo_path

# Create your models here.


class PicnicPhoto(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to=picnic_photo_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title if self.title else f"Photo {self.id}"

# --------------------------------------------------------------------------------------------------------------