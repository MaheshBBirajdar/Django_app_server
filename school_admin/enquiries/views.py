from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Enquiry
from .forms import EnquiryForm
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.decorators import login_required


@login_required(login_url='/login/')
def enquiry_list(request):
    status_order = {'NEW': 0, 'RESPONDED': 1, 'CLOSED': 2}
    enquiries = sorted(
        Enquiry.objects.all(),
        key=lambda e: status_order.get(e.status, 99)
    )
    return render(request, 'enquiries/enquiry_list.html', {'enquiries': enquiries})

@login_required(login_url='/login/')
def enquiry_create(request):
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Enquiry submitted successfully.")
            return redirect('enquiry_list')
    else:
        form = EnquiryForm()
    return render(request, 'enquiries/enquiry_form.html', {'form': form})

@login_required(login_url='/login/')
def enquiry_detail(request, id):
    enquiry = get_object_or_404(Enquiry, id=id)
    return render(request, 'enquiries/enquiry_detail.html', {'enquiry': enquiry})

@login_required(login_url='/login/')
def enquiry_delete(request, id):
    enquiry = get_object_or_404(Enquiry, id=id)
    if request.method == 'POST':
        enquiry.delete()
        messages.success(request, "Enquiry deleted.")
        return redirect('enquiry_list')
    return render(request, 'enquiries/enquiry_confirm_delete.html', {'enquiry': enquiry})

@login_required(login_url='/login/')
def enquiry_reply(request, id):
    enquiry = get_object_or_404(Enquiry, id=id)
    if request.method == 'POST':
        response = request.POST.get('response', '').strip()
        if response:
            enquiry.response = response
            enquiry.status = 'RESPONDED'
            enquiry.responded_at = timezone.now()
            enquiry.save()
            # Email template selection
            if enquiry.enquiry_type == 'ADMISSION':
                subject = 'Admission Enquiry Response'
                body = f"Dear {enquiry.name},\n\nThank you for your admission enquiry.\n\n{response}\n\nBest regards,\nSchool Admin"
            elif enquiry.enquiry_type == 'COURSE':
                subject = 'Course Enquiry Response'
                body = f"Dear {enquiry.name},\n\nThank you for your interest in our courses.\n\n{response}\n\nBest regards,\nSchool Admin"
            elif enquiry.enquiry_type == 'GENERAL':
                subject = 'General Enquiry Response'
                body = f"Dear {enquiry.name},\n\nThank you for reaching out.\n\n{response}\n\nBest regards,\nSchool Admin"
            else:
                subject = 'Enquiry Response'
                body = f"Dear {enquiry.name},\n\n{response}\n\nBest regards,\nSchool Admin"
            # Send email if email exists
            if enquiry.email:
                send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [enquiry.email], fail_silently=True)
            messages.success(request, "Reply sent and enquiry marked as responded.")
            # return redirect('enquiry_detail', id=enquiry.id)
            return redirect('enquiry_list')
        else:
            messages.error(request, "Response cannot be empty.")
    return render(request, 'enquiries/enquiry_reply_form.html', {'enquiry': enquiry})


@login_required(login_url='/login/')
def enquiry_close(request, id):
    enquiry = get_object_or_404(Enquiry, id=id)
    if request.method == 'POST':
        enquiry.status = 'CLOSED'
        enquiry.closed_at = timezone.now()
        enquiry.save()
        messages.success(request, "Enquiry closed.")
        return redirect('enquiry_detail', id=enquiry.id)
    return render(request, 'enquiries/enquiry_confirm_close.html', {'enquiry': enquiry})