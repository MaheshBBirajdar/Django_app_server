from django.contrib import admin
from .models import Enquiry


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    """
    Admin interface for the Enquiry model.
    """
    list_display = ('name', 'enquiry_type', 'status', 'created_at', 'responded_at')
    list_filter = ('enquiry_type', 'status', 'created_at')
