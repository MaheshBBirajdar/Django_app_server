from django.urls import path
from attendanci import views

urlpatterns = [
    
    path('export/attendance/summary/class/<int:class_id>/', views.export_attendance_monthwise, name='export_attendance_summary_monthwise'),
    path("attendance/", views.attendance_index, name="attendance_index"),
    path("attendance/class/<int:class_id>/", views.attendance_by_class, name="attendance_by_class"),

]
