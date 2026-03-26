from django.urls import path
from subjects import views

urlpatterns = [
    path('subject/add/', views.subject_create, name='subject_create'),
    path('subject/add/<int:class_id>/', views.subject_create, name='subject_create_for_class'),
    path('subject/<int:pk>/edit/', views.subject_edit, name='subject_edit'),
    path('subject/<int:pk>/delete/', views.subject_delete, name='subject_delete'),

    path("syllabus/dashboard", views.syllabus_dashboard, name="syllabus_dashboard"),
    path('syllabus/class/<int:class_id>/', views.class_detail, name='class_detail'),
    path('syllabus/add/', views.syllabus_create, name='syllabus_create'),
    path('syllabus/<int:pk>/edit/', views.syllabus_edit, name='syllabus_edit'),
    path('syllabus/<int:pk>/delete/', views.syllabus_delete, name='syllabus_delete'),
    path('syllabus/<int:pk>/', views.syllabus_detail, name='syllabus_detail'),

]
