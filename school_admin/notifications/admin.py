from django.contrib import admin
from .models import NotificationLog, EmailGroup, ContactGroup, StaffEmailGroup, StaffContactGroup

@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
	list_display = ('admission', 'recipient_email', 'subject', 'status', 'sent_at')
	search_fields = ('recipient_email', 'subject', 'admission__application_no')
	list_filter = ('status', 'sent_at')

@admin.register(EmailGroup)
class EmailGroupAdmin(admin.ModelAdmin):
	list_display = ('student_name', 'student_class', 'email')
	search_fields = ('student_name', 'student_class', 'email')

@admin.register(ContactGroup)
class ContactGroupAdmin(admin.ModelAdmin):
	list_display = ('student_name', 'student_class', 'contact_number1', 'contact_number2')
	search_fields = ('student_name', 'student_class', 'contact_number1', 'contact_number2')

@admin.register(StaffEmailGroup)
class StaffEmailGroupAdmin(admin.ModelAdmin):
	list_display = ('staff_name', 'staff_class', 'email')
	search_fields = ('staff_name', 'staff_class', 'email')

@admin.register(StaffContactGroup)
class StaffContactGroupAdmin(admin.ModelAdmin):
	list_display = ('staff_name', 'staff_class', 'contact_number')
	search_fields = ('staff_name', 'staff_class', 'contact_number')
