from django.urls import path
from exams import views

urlpatterns = [
    # Dashboard
    path('exams/dashboard/', views.exam_dashboard, name='exam_dashboard'),
    
    # Class specific exams
    path('exams/classes/<int:class_id>/', views.class_exams, name='class_exams'),
    
    # Exam CRUD
    path('exams/create/', views.exam_create, name='exam_create'),
    path('exams/<int:exam_id>/edit/', views.exam_edit, name='exam_edit'),
    path('exams/<int:exam_id>/delete/', views.exam_delete, name='exam_delete'),
    path('exams/<int:exam_id>/detail/', views.exam_detail, name='exam_detail'),
    
]