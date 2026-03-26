from django.contrib import admin
from .models import PicnicPhoto

# Register your models here.

@admin.register(PicnicPhoto)
class PicnicPhotoAdmin(admin.ModelAdmin):
    """
    Admin interface for the PicnicPhoto model.
    """
    list_display = ['id', 'title', 'image', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['title']
    ordering = ['-uploaded_at']