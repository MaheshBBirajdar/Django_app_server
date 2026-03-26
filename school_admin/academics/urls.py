from django.urls import path
from academics import views

urlpatterns = [
    
    path('festival/list/', views.festival_list, name='festival_list'),
    path('festival/create/', views.festival_create, name='festival_create'),
    path('festival/<int:pk>/update/', views.festival_update, name='festival_update'),
    path('festival/<int:pk>/delete/', views.festival_delete, name='festival_delete'),

    path('holiday/list/', views.holiday_list, name='holiday_list'),
    path('holiday/create/', views.holiday_create, name='holiday_create'),  
    path('holiday/<int:pk>/update/', views.holiday_update, name='holiday_update'),
    path('holiday/<int:pk>/delete/', views.holiday_delete, name='holiday_delete'),

    path('activity/list/', views.activity_list, name='activity_all'),
    path('activity/create/', views.activity_create, name='activity_create'),
    path('activity/<int:pk>/update/', views.activity_update, name='activity_update'),
    path('activity/<int:pk>/delete/', views.activity_delete, name='activity_delete'),

    path('participation/list/', views.participation_list, name='participation_list'),
    path('participation/add/', views.add_participation, name='add_participation'),
    path('participation/cancel/<int:participation_id>/', views.cancel_participation, name='cancel_participation'),  

]
