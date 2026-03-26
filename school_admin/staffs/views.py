from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import StaffForm
from django.contrib import messages
from .models import StudentClass
from .models import Staff
from notifications.models import StaffContactGroup, StaffEmailGroup
from notifications.utils import send_staff_welcome_email

# Create your views here.


@login_required(login_url='/login/')
def staff_detail(request, staff_id):
    # Get the staff object or return 404
    staff = get_object_or_404(Staff, id=staff_id)
    
    history = [
        {"date": staff.created_at.strftime("%Y-%m-%d"), "action": "Staff record created"},
    ]
    if staff.date_of_joining:
        history.append({"date": staff.date_of_joining.strftime("%Y-%m-%d"), "action": "Joined institution"})

    context = {
        "staff": staff,
        "history": history,
    }
    return render(request, "staffs/staff_detail.html", context)


# List Staff
@login_required(login_url='/login/')
def staff_list(request):
    # if request.user.is_superuser:
    #     staffs = Staff.objects.select_related("staff_class").all().order_by("first_name", "last_name")
    # else:
    #     staffs = Staff.objects.select_related("staff_class").filter(created_by=request.user).order_by("first_name", "last_name")

    staffs = Staff.objects.select_related("staff_class").all().order_by("first_name", "last_name")

    # Filtering
    staff_class_id = request.GET.get("staff_class")
    role = request.GET.get("role")

    if staff_class_id:
        staffs = staffs.filter(staff_class_id=staff_class_id) 
    if role:
        staffs = staffs.filter(role=role)

    # Pass available classes & roles for dropdowns
    all_classes = StudentClass.objects.all().order_by("name")
    all_roles = Staff.ROLE_CHOICES

    return render(
        request,
        "staffs/staff_list.html",
        {
            "staffs": staffs,
            "staff_class_id": staff_class_id,
            "role": role,
            "all_classes": all_classes,
            "all_roles": all_roles,
        },
    )


# Add Staff
@login_required(login_url='/login/')
def add_staff(request):
    # if not request.user.is_superuser:
    #     return render(request, "403.html", status=403)

    if request.method == "POST":
        form = StaffForm(request.POST, request.FILES)
        if form.is_valid():
            staff = form.save(commit=False)
            staff.created_by = request.user
            staff.save()

            # Add to StaffEmailGroup if email exists
            if staff.email:
                StaffEmailGroup.objects.create(
                    staff_name=f"{staff.first_name} {staff.last_name}",
                    staff_class=staff.staff_class.name if staff.staff_class else "",
                    email=staff.email
                )

            # Add to StaffContactGroup if phone number exists
            if staff.phone_number:
                StaffContactGroup.objects.create(
                    staff_name=f"{staff.first_name} {staff.last_name}",
                    staff_class=staff.staff_class.name if staff.staff_class else "",
                    contact_number=staff.phone_number
                )

            messages.success(request, "Staff added successfully.")
            send_staff_welcome_email(staff)
            return redirect("staff_list")
    else:
        form = StaffForm()
    return render(request, "staffs/staff_form.html", {"form": form, "title": "Add Staff", "staff": None})


# Edit Staff
@login_required(login_url='/login/')
def edit_staff(request, id):
    staff = get_object_or_404(Staff, id=id)
    # if not request.user.is_superuser:
    #     return render(request, "403.html", status=403)

    if request.method == "POST":
        form = StaffForm(request.POST, request.FILES, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, "Staff updated successfully.")
            return redirect("staff_list")
    else:
        form = StaffForm(instance=staff)
    return render(request, "staffs/staff_form.html", {"form": form, "title": "Edit Staff", "staff": staff})


# Delete Staff
@login_required(login_url='/login/')
def delete_staff(request, id):
    staff = get_object_or_404(Staff, id=id)
    # if not request.user.is_superuser:
    #     return render(request, "403.html", status=403)
    
    # Delete email entries for this staff
    StaffEmailGroup.objects.filter(
        staff_name=f"{staff.first_name} {staff.last_name}",
        staff_class=staff.staff_class.name if staff.staff_class else ""
    ).delete()

    # Delete contact entries for this staff
    StaffContactGroup.objects.filter(
        staff_name=f"{staff.first_name} {staff.last_name}",
        staff_class=staff.staff_class.name if staff.staff_class else ""
    ).delete()
    
    staff.delete()
    messages.success(request, "Staff deleted successfully.")
    return redirect("staff_list")

# -----------------------------------------------------------------------------------------------------------------------