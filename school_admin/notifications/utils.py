
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import NotificationLog
from django.urls import reverse
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from .models import EmailGroup
from classes.models import StudentClass
from django.db.models import Prefetch
from exams.models import Exam


DEV_DOMAIN = "http://127.0.0.1:8000"


def send_admission_approved_email(admission_instance):
    """
    Renders an HTML email and sends a notification upon admission approval.
    Logs the attempt to the NotificationLog model.
    """

    # 1. Calculate the 'next' URL (the target page after login)
    detail_path = reverse('admission_detail', args=[admission_instance.id])
    
    # 2. Construct the full absolute URL for the login button (http://127.0.0.1:8000/login/?next=/admissions/11/)
    login_url_with_next = f"{DEV_DOMAIN}/login/?next={detail_path}"
    

    # 2. Prepare context for the email template
    context = {
        'student_name': f"{admission_instance.student.first_name} {admission_instance.student.last_name}",
        'application_no': admission_instance.application_no,
        'student_class_name': admission_instance.student_class.student_class.name if admission_instance.student_class else 'N/A',
        'admission_date': admission_instance.admission_date.strftime('%B %d, %Y'),
        'parent_name': admission_instance.parent_name,
        'contact_email': settings.CONTACT_EMAIL, 
        'login_url_with_next': login_url_with_next,
    }

    # 2. Render the HTML content
    html_message = render_to_string('notifications/admission_approved.html', context)
    subject = f"Congratulations! Your Admission Application ({admission_instance.application_no}) is Approved"
    recipient_list = [admission_instance.parent_email]
    
    # Fallback/System email
    if not recipient_list or not recipient_list[0]:
        print(f"Admission {admission_instance.id} approved but no parent email provided.")
        return

    try:
        # 3. Send the email
        send_mail(
            subject=subject,
            message=f"Your admission is approved. Please view the HTML version for details: {subject}", # Plain text fallback
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            html_message=html_message,
            fail_silently=False, # Raises an exception on failure
        )
        
        # # 4. Log the success
        # NotificationLog.objects.create(
        #     admission=admission_instance,
        #     recipient_email=admission_instance.parent_email,
        #     subject=subject,
        #     status='SENT'
        # )
        print(f"Admission approval email sent successfully for application {admission_instance.application_no}.")
        
    except Exception as e:
        # 5. Log the failure
        NotificationLog.objects.create(
            admission=admission_instance,
            recipient_email=admission_instance.parent_email,
            subject=subject,
            status='FAILED',
            error_message=str(e)
        )
        print(f"Failed to send admission approval email for application {admission_instance.application_no}: {e}")



def send_exam_email(action, exam=None, schedule=None):
    """
    Send full exam timetable when exam/schedule is added/updated/deleted
    """
    if schedule:
        student_class = schedule.exam.student_class
    elif exam:
        student_class = exam.student_class
    else:
        return

    # Get all emails of the class
    emails = EmailGroup.objects.filter(student_class=student_class.name).values_list('email', flat=True)
    if not emails:
        return

    # Build classes context only for the student's class
    classes = StudentClass.objects.filter(id=student_class.id).prefetch_related(
        Prefetch('exams', queryset=Exam.objects.prefetch_related('schedules__subject'))
    )

    context = {
        'action': action,
        'exam': exam,
        'schedule': schedule,
        'class_name': student_class.name,
        'classes': classes,
    }

    subject = f"Exam Timetable - {student_class.name}"
    html_content = render_to_string('notifications/exam_timetable_email.html', context)

    msg = EmailMultiAlternatives(subject=subject, body=html_content, to=list(emails))
    msg.attach_alternative(html_content, "text/html")
    msg.send()


def send_staff_welcome_email(staff_instance):
    """
    Sends a stylish welcome email to a newly added staff member.
    """
    if not staff_instance.email:
        return

    context = {
        'staff_name': f"{staff_instance.first_name} {staff_instance.last_name}",
        'role': staff_instance.get_role_display() if hasattr(staff_instance, 'get_role_display') else staff_instance.role,
        'date_of_joining': staff_instance.date_of_joining.strftime('%B %d, %Y') if staff_instance.date_of_joining else '-',
        'staff_class': staff_instance.staff_class.name if staff_instance.staff_class else '-',
    }

    subject = f"Welcome to the Team, {context['staff_name']}!"
    html_message = render_to_string('notifications/staff_welcome.html', context)
    recipient_list = [staff_instance.email]

    try:
        send_mail(
            subject=subject,
            message=f"Welcome to the team! Please view the HTML version for details.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            html_message=html_message,
            fail_silently=False,
        )
        print(f"Welcome email sent to staff {staff_instance.email}.")
    except Exception as e:
        print(f"Failed to send welcome email to staff {staff_instance.email}: {e}")