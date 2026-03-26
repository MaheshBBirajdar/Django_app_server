from django.urls import path
from . import views

urlpatterns = [
    path('groups/', views.notification_groups, name='notification_groups'),
    path('groups/emails/', views.email_group_list, name='email_group_list'),
    path('groups/contacts/', views.contact_group_list, name='contact_group_list'),
    path('groups/staff-emails/', views.staff_email_group_list, name='staff_email_group_list'),
    path('groups/staff-contacts/', views.staff_contact_group_list, name='staff_contact_group_list'),
]
