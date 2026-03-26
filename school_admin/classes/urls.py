from django.urls import path
from classes import views

urlpatterns = [

    path('classes/add/', views.add_classes, name='add_classes'),
    path('classes/all/', views.view_all_classes, name='view_all_classes'),
    path('edit-class/<int:pk>/', views.edit_class, name='edit_class'),
    path('delete-class/<int:pk>/', views.delete_class, name='delete_class'),

]
