from django.urls import path
from admissions import views

urlpatterns = [
    path('home/', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('logout/page/', views.logout_page, name='logout_page'),

    path("export/admission/summary/", views.export_admission_summary, name="export_admission_summary"),

    path('admission/new/', views.admission_form, name='admission_form'),
    path('admission/<int:id>/', views.admission_detail, name='admission_detail'),
    path("admission/<int:id>/print/", views.admission_print, name="admission_print"),
    path('admission/cancel/<int:admission_id>/', views.cancel_admission, name='cancel_admission'),
    path('admission/delete/<int:admission_id>/', views.delete_admission, name='delete_admission'),
    path('admission/delete_all/', views.delete_all_admissions, name='delete_all_admissions'),
    path('admission/approve/<int:admission_id>/', views.approve_admission, name='approve_admission'),
    path('admission/summary/', views.admission_summary, name='admission_summary'),  
    path('admission/dashboard/', views.admission_dashboard, name='admission_dashboard'),

    path('admission/<int:id>/<str:doc_type>/approve/', views.approve_document, name='approve_document'),
    path('admission/<int:id>/<str:doc_type>/reject/', views.reject_document, name='reject_document'),
    path('admission/<int:id>/<str:doc_type>/upload/', views.add_document, name='add_document'),

    path('fee-structure/create/', views.create_fee_structure, name='create_fee_structure'),
    path('admission/<int:student_id>/payment/', views.add_payment, name='add_payment'),
    path('admission/<int:admission_id>/refund/', views.initiate_refund, name='initiate_refund'),
    path('refund/complete/<int:refund_id>/', views.mark_refund_completed, name='mark_refund_completed'),
    
]
