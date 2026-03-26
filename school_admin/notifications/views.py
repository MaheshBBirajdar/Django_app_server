from django.shortcuts import render, get_object_or_404
from .models import EmailGroup, ContactGroup, StaffEmailGroup, StaffContactGroup
from django.contrib.auth.decorators import login_required


@login_required(login_url='/login/')
def notification_groups(request):
	email_count = EmailGroup.objects.count()
	contact_count = ContactGroup.objects.count()
	staff_email_count = StaffEmailGroup.objects.count()
	staff_contact_count = StaffContactGroup.objects.count()
	return render(request, 'notifications/group_cards.html', {
		'email_count': email_count,
		'contact_count': contact_count,
		'staff_email_count': staff_email_count,
		'staff_contact_count': staff_contact_count,
	})

@login_required(login_url='/login/')
def email_group_list(request):
	emails = EmailGroup.objects.all()
	return render(request, 'notifications/email_group_list.html', {'emails': emails})

@login_required(login_url='/login/')
def contact_group_list(request):
	contacts = ContactGroup.objects.all()
	return render(request, 'notifications/contact_group_list.html', {'contacts': contacts})

@login_required(login_url='/login/')
def staff_email_group_list(request):
	staff_emails = StaffEmailGroup.objects.all()
	return render(request, 'notifications/staff_email_group_list.html', {'staff_emails': staff_emails})

@login_required(login_url='/login/')
def staff_contact_group_list(request):
	staff_contacts = StaffContactGroup.objects.all()
	return render(request, 'notifications/staff_contact_group_list.html', {'staff_contacts': staff_contacts})

