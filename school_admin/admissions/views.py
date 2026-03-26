from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, StudentForm, PaymentForm, AdmissionForm, FeeStructureForm, RefundForm
from django.contrib import messages
import os
from django.http import HttpResponse
from .models import Student, Admission, FeeStructure, StudentClass, Refund
from academics.models import Holiday
from attendanci.models import Attendance
from django.db.models import Count, Q, Sum, F
from .utils import _auto_adjust
from django.utils import timezone
from django.conf import settings
from datetime import datetime, date
import calendar
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side, Alignment, Font
from notifications.utils import send_admission_approved_email
from notifications.models import EmailGroup, ContactGroup
from django.contrib.auth.models import Group
from django.db import transaction


# Create your views here.
def home(request):
    return render(request, 'admissions/home.html')


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            role = form.cleaned_data['role']
            email = form.cleaned_data['email']
            user.email = email

            # Save user first
            user.save()

            # ✅ Automatically create groups if they don’t exist
            groups = ['superuser', 'adminuser', 'staff', 'student']
            for g in groups:
                Group.objects.get_or_create(name=g)

            # ✅ Assign user to correct group
            group = Group.objects.get(name=role)
            user.groups.add(group)

            # ✅ Set Django superuser flag if chosen
            if role == 'superuser':
                user.is_superuser = True
                user.is_staff = True
                user.save()
            elif role == 'adminuser':
                user.is_staff = True  # can access admin site if needed
                user.save()

            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'admissions/register.html', {'form': form})



def logout_page(request):
    return render(request, 'admissions/logout_page.html')


@login_required(login_url='/login/')
def admission_summary(request):
    """Admin home tab -> show summary by class & status"""
    # if not request.user.is_superuser:
    #     return redirect("admission_dashboard")
    
    year = datetime.today().year

    # Count by class using the new Admission model
    class_summary = Admission.objects.values("student_class__student_class__name").order_by("student_class__student_class__name").annotate(
        total=Count("id"),
        approved=Count("id", filter=Q(status="APPROVED")),
        pending=Count("id", filter=Q(status="PENDING")),
        cancelled=Count("id", filter=Q(status="CANCELLED")),
    )
    return render(request, "admissions/admission_summary.html", {"class_summary": class_summary, "year": year})



@login_required(login_url='/login/')
def admission_dashboard(request):
    """Admin & User Dashboard with filters, search, and sort (with toggle + filter count)"""
    if request.user.is_superuser:
        # Admin can see all
        admissions = Admission.objects.all()
        template_name = "admissions/admission_dashboard.html"
    else:
        # Parent/student sees only their own admissions
        admissions = Admission.objects.filter(created_by=request.user)
        template_name = "admissions/dashboard_user.html"

    # Annotate with total payments
    admissions = admissions.annotate(total_payment=Sum('student__payments__amount'))

    # --- Available classes ---
    available_classes = StudentClass.objects.filter(fee_structure__admissions__isnull=False).distinct().order_by('name')


    # --- Filtering ------------------------
    status = request.GET.get("status")
    student_class = request.GET.get("class")
    admission_stage = request.GET.get("stage")
    payment = request.GET.get("payment")

    applied_filters = 0
    if status:
        admissions = admissions.filter(status=status)
        applied_filters += 1
    if student_class:
        admissions = admissions.filter(student_class__student_class__name__iexact=student_class)
        applied_filters += 1
    if admission_stage:
        admissions = admissions.filter(admission_stage=admission_stage)
        applied_filters += 1
    if payment:
        if payment == "Paid":
            admissions = admissions.filter(total_payment__gte=F('student_class__admission_fees'))
        elif payment == "Partial":
            admissions = admissions.filter(total_payment__gt=0, total_payment__lt=F('student_class__admission_fees'))
        elif payment == "Unpaid":
            admissions = admissions.filter(total_payment__isnull=True) | admissions.filter(total_payment=0)
        applied_filters += 1


    # --- Search (case-insensitive) ---
    query = request.GET.get("q")
    if query:
        admissions = admissions.filter(
            Q(student__first_name__icontains=query) |
            Q(student__last_name__icontains=query) |
            Q(application_no__icontains=query)
        )


    # --- Sorting with toggle ---
    sort = request.GET.get("sort")
    order = request.GET.get("order", "asc")  # default ascending

    if sort == "name":
        sort_field = "student__first_name"
    elif sort == "class":
        sort_field = "student_class__student_class__name"
    elif sort == "date":
        sort_field = "admission_date"
    elif sort == "status":
        sort_field = "status"
    elif sort == 'app_no':
        sort_field = "application_no"
    elif sort == 'payment':
        sort_field = "total_payment"
    else:
        sort_field = "-created_at"  # default latest first

    if order == "desc":
        sort_field = f"-{sort_field}"

    admissions = admissions.order_by(sort_field)

    return render(
        request, template_name,
        {
            "admissions": admissions,
            "status": status,
            "student_class": student_class,
            "admission_stage": admission_stage,
            "query": query,
            "sort": sort,
            "payment": payment, 
            "order": order,
            "applied_filters": applied_filters,
            "available_classes": available_classes,
        },
    )


@login_required(login_url='/login/')
def delete_all_admissions(request):
    """Delete all admissions (Admin deletes all, user deletes own)"""
    if request.method == "POST":  # to prevent accidental GET deletions
        if request.user.is_superuser:
            deleted_count, _ = Admission.objects.all().delete()
            messages.success(request, f"✅ Deleted {deleted_count} admissions (Admin).")
        else:
            deleted_count, _ = Admission.objects.filter(created_by=request.user).delete()
            messages.success(request, f"✅ Deleted {deleted_count} of your admissions.")

    # Redirect back to dashboard
    return redirect("admission_dashboard")

# -----------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def admission_form(request):
    if request.method == "POST":
        student_form = StudentForm(request.POST, request.FILES)
        admission_form = AdmissionForm(request.POST, request.FILES)
        if student_form.is_valid() and admission_form.is_valid():
            # Save the new Student instance first
            student = student_form.save()
            # Then save the new Admission instance, linking it to the student
            admission = admission_form.save(commit=False)
            admission.student = student
            admission.created_by = request.user
            admission.save()
            messages.success(request, "Admission application created successfully.")
            # return redirect("admission_detail", id=admission.id)
            return redirect("admission_dashboard")

    else:
        student_form = StudentForm()
        admission_form = AdmissionForm()
    return render(request, "admissions/admission_form.html", {"student_form": student_form, "admission_form": admission_form})


@login_required(login_url='/login/')
def admission_detail(request, id):
    admission = get_object_or_404(Admission, id=id)
    # if not (request.user.is_superuser or admission.created_by == request.user):
    #     return render(request, "403.html", status=403)

    attendance_history = get_attendance_history(admission.student)
    refund_history = admission.refunds.all().order_by('-refund_date')

    return render(request, "admissions/admission_detail.html", {
        "admission": admission,
        "attendance_history": attendance_history,
        "refund_history": refund_history,
    })


@login_required(login_url='/login/')
def admission_print(request, id):
    """
    Print-friendly Admission Application
    """
    admission = get_object_or_404(Admission, id=id)
    # if not (request.user.is_superuser or admission.created_by == request.user):
    #     return render(request, "403.html", status=403)

    attendance_history = get_attendance_history(admission.student)

    return render(request, "admissions/admission_print.html", {
        "admission": admission,
        "attendance_history": attendance_history,
    })


def get_attendance_history(student):
    """
    Reusable function to calculate month-wise attendance
    """
    attendances = Attendance.objects.filter(student=student)

    # Organize attendance by month
    month_stats = {}
    for att in attendances:
        month_key = (att.date.year, att.date.month)
        if month_key not in month_stats:
            month_stats[month_key] = {"present": 0, "dates": set()}

        if att.status == "P":
            month_stats[month_key]["present"] += 1

        month_stats[month_key]["dates"].add(att.date)

    attendance_history = []
    for (year, month), stats in sorted(month_stats.items()):
        # Total days in month
        total_days = calendar.monthrange(year, month)[1]
        all_days = [date(year, month, day) for day in range(1, total_days + 1)]

        # Holidays
        holidays = set(
            Holiday.objects.filter(date__year=year, date__month=month).values_list("date", flat=True)
        )

        # Working days = all weekdays except Sunday & holidays
        working_days = [d for d in all_days if d.weekday() != 6 and d not in holidays]

        present = stats["present"]
        total_working = len(working_days)
        rate = round((present / total_working) * 100, 2) if total_working > 0 else 0

        attendance_history.append({
            "month": calendar.month_name[month],
            "year": year,
            "present": present,
            "working": total_working,
            "rate": rate,
        })

    return attendance_history
# -----------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def approve_admission(request, admission_id):
    """
    Approves a student's admission after verifying payment and required documents.
    Also adds parent email and contact(s) to respective groups.
    """
    admission = get_object_or_404(Admission, id=admission_id)
    
    # Check if the user is superuser and if admission is pending
    if not request.user.is_superuser or admission.status != 'PENDING':
        messages.error(request, "You do not have permission to perform this action or the admission is not pending.")
        return redirect('admission_detail', id=admission.id)

    # Verify required documents
    required_documents_verified = (
        admission.student.photo_verified and 
        (admission.birth_certificate_verified or 
         admission.government_id_verified or 
         admission.transfer_certificate_verified)
    )

    if not required_documents_verified:
        messages.error(request, "Cannot approve admission. A verified photo and at least one other document are required.")   
        return redirect("admission_dashboard")

    # Approve the admission
    admission.status = "APPROVED"
    admission.admission_stage = "ADMITTED"
    admission.admission_date = timezone.now().date()
    admission.save()

    # Add parent email to EmailGroup
    if admission.parent_email:
        EmailGroup.objects.create(
            student_name=f"{admission.student.first_name} {admission.student.last_name}",
            student_class=admission.student_class.student_class.name if admission.student_class else "",
            email=admission.parent_email
        )
        print(f"Added {admission.parent_email} to EmailGroup.")

    # Add contact numbers to ContactGroup (single row, two columns)
    ContactGroup.objects.create(
        student_name=f"{admission.student.first_name} {admission.student.last_name}",
        student_class=admission.student_class.student_class.name if admission.student_class else "",
        contact_number1=admission.phone_number,
        contact_number2=admission.alternate_phone if admission.alternate_phone else None
    )
    print(f"Added {admission.phone_number} & {admission.alternate_phone} to ContactGroup.")

    # Send email notification
    if admission.parent_email:
        send_admission_approved_email(admission)
    else:
        messages.warning(request, f"Admission approved for {admission.student}, but no email was provided for notification.")

    messages.success(request, f"Admission approved for {admission.student}. Email and contact info saved to groups.")
    return redirect("admission_dashboard")



@login_required(login_url='/login/')
def cancel_admission(request, admission_id):
    admission = get_object_or_404(Admission, id=admission_id)
    if request.user.is_superuser or admission.created_by == request.user:
        admission.status = "CANCELLED"
        admission.cancelled_by = request.user  # track canceller
        admission.save()
        messages.warning(request, f"Admission cancelled for {admission.student}.")
    return redirect("admission_dashboard")



@login_required(login_url='/login/')
def delete_admission(request, admission_id):
    admission = get_object_or_404(Admission, id=admission_id)

    if request.user.is_superuser or admission.created_by == request.user:
        # Delete email from EmailGroup
        if admission.parent_email:
            EmailGroup.objects.filter(
                student_name=f"{admission.student.first_name} {admission.student.last_name}",
                student_class=admission.student_class.student_class.name if admission.student_class else "",
                email=admission.parent_email
            ).delete()

        # Delete ContactGroup row for this student/class
        ContactGroup.objects.filter(
            student_name=f"{admission.student.first_name} {admission.student.last_name}",
            student_class=admission.student_class.student_class.name if admission.student_class else "",
            contact_number1=admission.phone_number,
            contact_number2=admission.alternate_phone if admission.alternate_phone else None
        ).delete()

        # Delete the admission
        admission.delete()
        messages.error(request, "Admission and associated email/contact info deleted successfully.")

    return redirect("admission_dashboard")


# -----------------------------------------------------------------------------------------------------------------------


@login_required(login_url='/login/')
def create_fee_structure(request):
    """
    Allows a superuser to create or update fee structures for different classes.
    """
    if not request.user.is_superuser:
        messages.error(request, "You do not have permission to access this page.")
        return redirect("admission_dashboard")

    if request.method == 'POST':
        form = FeeStructureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"Fee structure for {form.cleaned_data['student_class']} class has been saved successfully.")
            return redirect('view_all_classes')  # Redirect to the same page to add another
    else:
        form = FeeStructureForm()

    # Get all existing fee structures to display in the template
    fee_structures = FeeStructure.objects.all().order_by('student_class')

    context = {
        'form': form,
        'fee_structures': fee_structures
    }
    return render(request, 'admissions/create_fee_structure.html', context)


@login_required(login_url='/login/')
def add_payment(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if not (request.user.is_superuser or student.admission.created_by == request.user):
        return render(request, "403.html", status=403)

    if request.method == "POST":
        form = PaymentForm(request.POST, student=student)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.student = student
            payment.save()
            messages.success(request, "Payment added successfully.")
            return redirect("admission_detail", id=student.admission.id)
    else:
        form = PaymentForm(student=student)
    return render(request, "admissions/add_payment.html", {"form": form, "student": student})

# -----------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def export_admission_summary(request):
    """Export admission summary with multiple sheets (all + classwise)"""
    if not request.user.is_superuser:
        return render(request, "403.html", status=403)

    wb = Workbook()

    # --- Style definitions ---
    bold_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center")
    left_align = Alignment(horizontal="left", vertical="center")
    header_fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # ---------------- Sheet 1: All Summary ----------------
    ws = wb.active
    ws.title = "All Summary"

    headers = ["Sr No", "Class", "Total", "Approved", "Pending", "Cancelled"]
    ws.append(headers)

    # Style header
    for col_num, cell in enumerate(ws[1], start=1):
        cell.font = bold_font
        cell.alignment = center_align
        cell.fill = header_fill
        cell.border = thin_border

    class_summary = FeeStructure.objects.all().order_by('student_class')

    for idx, fee_structure in enumerate(class_summary, start=1):
        class_name = fee_structure.student_class.name
        admissions_in_class = Admission.objects.filter(student_class=fee_structure)
        
        total = admissions_in_class.count()
        approved = admissions_in_class.filter(status="APPROVED").count()
        pending = admissions_in_class.filter(status="PENDING").count()
        cancelled = admissions_in_class.filter(status="CANCELLED").count()

        # Append row data
        ws.append([idx, class_name, total, approved, pending, cancelled])

        # Apply alignment and borders
        for col_num in range(1, 7):  # 6 columns
            cell = ws.cell(row=ws.max_row, column=col_num)
            cell.border = thin_border
            if col_num == 2:  # Class column
                cell.alignment = left_align
            else:  # All other columns
                cell.alignment = center_align



    _auto_adjust(ws)

    # ---------------- Classwise Sheets ----------------
    all_fields = [
        # Student Identity:
        "first_name", "last_name", "date_of_birth",
        # Admission Details:
        "application_no", "applied_date", "admission_date", "status", "admission_stage",
        # Parent/Guardian Info:
        "parent_name", "relation_to_student", "phone_number", "alternate_phone", "parent_email", "address",
        # Documents & Verification:
        "photo", "photo_verified", "photo_rejected", "birth_certificate", "birth_certificate_verified", "birth_certificate_rejected","government_id", 
        "government_id_verified", "government_id_rejected", "transfer_certificate", "transfer_certificate_verified", "transfer_certificate_rejected",
        # Other:
        "remarks",
    ]

    BASE_URL = request.build_absolute_uri("/")[:-1]

    row_fill_colors = [PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid"),
                       PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")]

    for fee_structure in class_summary:
        admissions = Admission.objects.filter(student_class=fee_structure).order_by("id")

        if not admissions.exists():
            continue

        ws_class = wb.create_sheet(title=fee_structure.student_class.name)

        headers = ["Sr No"] + [field.replace("_", " ").title() for field in all_fields]
        ws_class.append(headers)

        # Style header
        for cell in ws_class[1]:
            cell.font = bold_font
            cell.alignment = center_align
            cell.fill = header_fill
            cell.border = thin_border

        for idx, a in enumerate(admissions, start=1):
            row_data = [idx]
            s = a.student
            
            for field in all_fields:
                value = getattr(a, field, getattr(s, field, ""))
                # Handle FileFields/ImageFields
                if field in ["birth_certificate", "government_id", "transfer_certificate", "photo"]:
                    if value and getattr(value, "name", None):
                        file_url = f"{BASE_URL}{settings.MEDIA_URL}{value.name}"
                        file_name = os.path.basename(value.name)
                        value = f'=HYPERLINK("{file_url}", "{file_name}")'
                    else:
                        value = ""
                row_data.append(value)

            ws_class.append(row_data)

            fill_color = row_fill_colors[idx % 2]  # alternating row color

            for col_num, val in enumerate(row_data, start=1):
                cell_obj = ws_class.cell(row=ws_class.max_row, column=col_num)
                cell_obj.border = thin_border
                # Hyperlink style
                if isinstance(val, str) and val.startswith('=HYPERLINK'):
                    cell_obj.style = "Hyperlink"
                else:
                    cell_obj.fill = fill_color
                # Alignment
                cell_obj.alignment = Alignment(wrap_text=True, horizontal="center" if col_num != 2 else "left", vertical="center")

        _auto_adjust(ws_class)

    file_name = "Admission_Summary_Report"
    download_date = datetime.now().year
    csv_name = f"{file_name}({download_date})"

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="{csv_name}.xlsx"'
    wb.save(response)
    return response

# -----------------------------------------------------------------------------------------------------------------------


@login_required(login_url='/login/')
def add_document(request, id, doc_type):
    # This view now updates the Admission model, not Student
    admission = get_object_or_404(Admission, id=id)

    if not (request.user.is_superuser or admission.created_by == request.user):
        messages.error(request, "You do not have permission to perform this action.")
        return redirect('admission_detail', id=admission.id)
    
    doc_field_map = {
        'birth_certificate': 'Birth Certificate',
        'government_id': 'Government ID',
        'transfer_certificate': 'Transfer Certificate',
        'photo': 'Photo',
    }
    
    doc_name = doc_field_map.get(doc_type, 'Document')

    if request.method == 'POST':
        uploaded_file = request.FILES.get('document')
        if uploaded_file:
            # Handle photo upload on the Student model, others on Admission
            if doc_type == 'photo':
                setattr(admission.student, 'photo', uploaded_file)
                admission.student.save()
            else:
                setattr(admission, doc_type, uploaded_file)
                admission.save()
            messages.success(request, f"{doc_name} has been successfully uploaded.")
            return redirect('admission_detail', id=admission.id)
        else:
            messages.error(request, "No file was uploaded. Please try again.")

    context = {
        'admission': admission,
        'doc_type': doc_type,
        'doc_name': doc_name,
    }
    return render(request, 'admissions/add_document.html', context)

@login_required(login_url='/login/')
def approve_document(request, id, doc_type):
    admission = get_object_or_404(Admission, id=id)

    if not (request.user.is_superuser or admission.created_by == request.user):
        messages.error(request, "You do not have permission to perform this action.")
        return redirect('admission_detail', id=admission.id)

    # Map of document type to its related fields on the respective models
    doc_field_map = {
        'birth_certificate': (admission, 'birth_certificate_verified', 'birth_certificate_rejected'),
        'government_id': (admission, 'government_id_verified', 'government_id_rejected'),
        'transfer_certificate': (admission, 'transfer_certificate_verified', 'transfer_certificate_rejected'),
        'photo': (admission.student, 'photo_verified', 'photo_rejected'),
    }

    if doc_type in doc_field_map:
        obj, verified_field, rejected_field = doc_field_map[doc_type]

        # Set the verification status
        setattr(obj, verified_field, True)
        setattr(obj, rejected_field, False)

        obj.save()
        messages.success(request, f"{doc_type.replace('_', ' ').title()} has been verified.")

        # Check if all the required documents are now verified
        required_docs_verified = (
            admission.student.photo_verified and
            (admission.birth_certificate_verified or admission.government_id_verified or admission.transfer_certificate_verified)
        )

        if required_docs_verified:
            # If all are verified, update the admission stage
            admission.admission_stage = 'DOCUMENT_VERIFICATION'
            admission.save()
            messages.info(request, "Required documents have been verified.")
    else:
        messages.error(request, "Invalid document type specified.")

    return redirect('admission_detail', id=admission.id)


@login_required(login_url='/login/')
def reject_document(request, id, doc_type):
    admission = get_object_or_404(Admission, id=id)

    if not (request.user.is_superuser or admission.created_by == request.user):
        messages.error(request, "You do not have permission to perform this action.")
        return redirect('admission_detail', id=admission.id)

    # Map of document type to its related fields on the respective models
    doc_field_map = {
        'birth_certificate': (admission, 'birth_certificate_verified', 'birth_certificate_rejected'),
        'government_id': (admission, 'government_id_verified', 'government_id_rejected'),
        'transfer_certificate': (admission, 'transfer_certificate_verified', 'transfer_certificate_rejected'),
        'photo': (admission.student, 'photo_verified', 'photo_rejected'),
    }

    if doc_type in doc_field_map:
        obj, verified_field, rejected_field = doc_field_map[doc_type]

        # Set the rejection status
        setattr(obj, verified_field, False)
        setattr(obj, rejected_field, True)

        obj.save()
        messages.info(request, f"{doc_type.replace('_', ' ').title()} has been rejected. ❌")
        
        # Reset admission stage if a document is rejected after being previously verified
        if admission.admission_stage == 'DOCUMENT_VERIFICATION':
            admission.admission_stage = 'APPLIED'
            admission.save()
            messages.info(request, "A document was rejected. Admission stage reset to 'Applied'.")
    else:
        messages.error(request, "Invalid document type specified.")

    return redirect('admission_detail', id=admission.id)

# -----------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def initiate_refund(request, admission_id):
    admission = get_object_or_404(Admission, id=admission_id)

    # ✅ Only superusers can initiate refund & it must be eligible
    if not (request.user.is_superuser and admission.is_refund_eligible):
        messages.error(request, "Refund not eligible or permission denied.")
        return redirect("admission_detail", id=admission.id)

    total_paid = admission.payment_done

    if request.method == "POST":
        form = RefundForm(request.POST, admission=admission)
        if form.is_valid():
            with transaction.atomic():
                refund = form.save(commit=False)
                refund.admission = admission
                refund.amount = total_paid  # override to ensure accuracy
                refund.refund_date = timezone.now().date()
                refund.status = "INITIATED"
                refund.save()

                admission.refund_status = "INITIATED"
                admission.refund_date = refund.refund_date
                admission.save()

            messages.success(request, f"Refund of ₹{total_paid} initiated for {admission.student}.")
            return redirect("admission_detail", id=admission.id)
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        form = RefundForm(admission=admission, initial={
            "amount": total_paid,
            "refund_date": timezone.now().date(),
        })

    return render(request, "admissions/initiate_refund.html", {
        "form": form,
        "admission": admission,
    })


@login_required(login_url='/login/')
def mark_refund_completed(request, refund_id):
    refund = get_object_or_404(Refund, id=refund_id)
    admission = refund.admission

    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to mark this refund as completed.")
        return redirect("admission_detail", id=admission.id)

    if refund.status == "COMPLETED":
        messages.info(request, "Refund already marked as completed.")
    else:
        refund.status = "COMPLETED"
        refund.completed_date = timezone.now().date()
        refund.save()

        admission.refund_status = "REFUNDED"
        admission.save()

        messages.success(request, f"Refund of ₹{refund.amount} for {admission.student} marked as completed.")

    return redirect("admission_detail", id=admission.id)








