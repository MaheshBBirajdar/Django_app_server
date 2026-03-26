from django.contrib import admin
from .models import Festival, Holiday, Activity, Participation

# Register your models here.


@admin.register(Festival)
class FestivalAdmin(admin.ModelAdmin):
    """
    Admin interface for the Festival model.
    """
    list_display = ['name', 'date', 'description']
    search_fields = ['name', 'description']
    list_filter = ['date']  


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    """
    Admin interface for the Holiday model.
    """
    list_display = ['name', 'date', 'description']
    search_fields = ['name', 'description']
    list_filter = ['date']  


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    """
    Admin interface for the Activity model.
    """
    list_display = ['name', 'activity_type', 'is_competitive', 'conduct_date', 'description']
    list_filter = ['activity_type', 'is_competitive']
    search_fields = ['name', 'description']
    list_editable = ['is_competitive']


@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    """
    Admin interface for the Participation model.
    """
    list_display = ['student', 'activity', 'registration_date', 'status', 'remarks']
    list_filter = ['activity', 'status']
    search_fields = ['student__first_name', 'student__last_name', 'activity__name']