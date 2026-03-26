from django.urls import path
from staffs import views

urlpatterns = [

    path('staff/<int:staff_id>/', views.staff_detail, name='staff_detail'),
    path("staff/list/", views.staff_list, name="staff_list"),
    path('staff/add/', views.add_staff, name='add_staff'),
    path('staff/edit/<int:id>/', views.edit_staff, name='edit_staff'),
    path('staff/delete/<int:id>/', views.delete_staff, name='delete_staff'),

]
