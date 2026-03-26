
from django.urls import path
from enquiries import views

urlpatterns = [
    path('enquiries/', views.enquiry_list, name='enquiry_list'),
    path('enquiries/new/', views.enquiry_create, name='enquiry_create'),
    path('enquiries/<int:id>/', views.enquiry_detail, name='enquiry_detail'),
    path('enquiries/<int:id>/delete/', views.enquiry_delete, name='enquiry_delete'),
    path('enquiries/<int:id>/reply/', views.enquiry_reply, name='enquiry_reply'),
    path('enquiries/<int:id>/close/', views.enquiry_close, name='enquiry_close'), 
]