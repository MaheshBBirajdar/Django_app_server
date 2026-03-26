from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import Attendance
from admissions.models import StudentClass, Admission, Student
from academics.models import Holiday
from datetime import datetime, date, timedelta
from collections import defaultdict
import calendar
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side, Alignment, Font


# Create your views here.


@login_required(login_url='/login/')
def attendance_index(request):
    """
    Show all classes with admitted/approved student counts in proper sequence.
    """
    # Define the proper class sequence
    class_sequence = ['PlayGroup', 'Nursery', 'LKG', 'UKG'] + [
        'First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth',
        'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Elevanth', 'Twelth'
    ]
    
    # Get all classes
    classes = StudentClass.objects.all()
    class_dict = {c.name: c for c in classes}
    class_data = []
    
    # Iterate through the sequence to maintain order
    for class_name in class_sequence:
        if class_name in class_dict:
            c = class_dict[class_name]
            admitted_count = Admission.objects.filter(
                student_class__student_class=c,
                admission_stage="ADMITTED",
                status="APPROVED",
            ).count()
            class_data.append({
                "class": c,
                "admitted_count": admitted_count,
            })
    
    # Add any classes that aren't in the predefined sequence (if any)
    existing_class_names = set(class_sequence)
    for c in classes:
        if c.name not in existing_class_names:
            admitted_count = Admission.objects.filter(
                student_class__student_class=c,
                admission_stage="ADMITTED",
                status="APPROVED",
            ).count()
            class_data.append({
                "class": c,
                "admitted_count": admitted_count,
            })

    return render(request, "attendanci/attendance_index.html", {"class_data": class_data})


def _get_students_for_class(student_class):
    """Get all students enrolled in the given class through approved admissions."""
    return Student.objects.filter(
        admission__student_class__student_class=student_class,
        admission__status='APPROVED'
    ).select_related('admission').order_by('first_name', 'last_name')


def _month_date_list(year, month):
    """Generate list of dates for the given month and year."""
    try:
        num_days = calendar.monthrange(year, month)[1]
        return [date(year, month, day) for day in range(1, num_days + 1)]
    except ValueError:
        # Handle invalid year/month combinations
        return []


@login_required(login_url='/login/')
def attendance_by_class(request, class_id):
    student_class = get_object_or_404(StudentClass, pk=class_id)

    # Get month & year from GET/POST or default to current month
    try:
        if request.method == "POST":
            month = int(request.POST.get("month", datetime.today().month))
            year = int(request.POST.get("year", datetime.today().year))
        else:
            month = int(request.GET.get("month", datetime.today().month))
            year = int(request.GET.get("year", datetime.today().year))
        if not (1 <= month <= 12):
            month = datetime.today().month
        if not (2000 <= year <= 2100):
            year = datetime.today().year
    except (ValueError, TypeError):
        month = datetime.today().month
        year = datetime.today().year

    date_list = _month_date_list(year, month)
    sundays = {d for d in date_list if d.weekday() == 6}
    holidays = Holiday.objects.filter(date__year=year, date__month=month)
    holiday_dates = defaultdict(list)
    for h in holidays:
        holiday_dates[h.date].append(h.name)
    holiday_dates = dict(holiday_dates)
    working_days = [d for d in date_list if d.weekday() != 6 and d not in holiday_dates]
    total_working_days = len(working_days)
    if not date_list:
        messages.error(request, "Invalid month/year combination.")
        return render(request, "attendance_grid.html", {"error": True})

    students = _get_students_for_class(student_class)
    if not students:
        messages.warning(request, f"No approved students found in class {student_class.name}.")

    attendance_qs = Attendance.objects.filter(
        student__in=students,
        date__year=year,
        date__month=month
    ).select_related('student')
    attendance_map = {(att.student_id, att.date): att for att in attendance_qs}

    today = date.today()
    prev_week_dates = [today - timedelta(days=i) for i in range(7, 0, -1)]
    next_week_dates = [today + timedelta(days=i) for i in range(1, 8)]
    updated = 0
    errors = []

    # Only superuser can mark attendance
    can_mark_attendance = request.user.is_superuser

    # ---- Auto-mark previous unmarked working days as Absent ----
    auto_marked_absent = 0
    if can_mark_attendance:
        for student in students:
            for d in working_days:
                if d >= today:
                    continue
                if (student.id, d) not in attendance_map:
                    Attendance.objects.create(
                        student_class=student_class,
                        student=student,
                        date=d,
                        status='A',
                    )
                    auto_marked_absent += 1

        if auto_marked_absent > 0:
            attendance_qs = Attendance.objects.filter(
                student__in=students,
                date__year=year,
                date__month=month
            ).select_related('student')
            attendance_map = {(att.student_id, att.date): att for att in attendance_qs}
            messages.info(request, f"{auto_marked_absent} unmarked past attendances were auto-marked as Absent.")

        # ---- Handle attendance form submission ----
        if request.method == "POST":
            for student in students:
                for d in date_list:
                    fieldname = f"att{student.id}_{d.day}"
                    val = request.POST.get(fieldname)

                    if val is not None and val in ["P", "A", "L"]:
                        try:
                            att = attendance_map.get((student.id, d))
                            if att:
                                if att.status != val:
                                    att.status = val
                                    att.save(update_fields=["status", "updated_at"])
                                    updated += 1
                            else:
                                Attendance.objects.create(
                                    student_class=student_class,
                                    student=student,
                                    date=d,
                                    status=val,
                                )
                                updated += 1
                        except Exception as e:
                            errors.append(
                                f"Error saving attendance for {student.first_name} {student.last_name} on {d}: {str(e)}"
                            )

            if errors:
                for error in errors:
                    messages.error(request, error)

            if updated > 0:
                messages.success(request, f"Successfully saved {updated} attendance records.")

            attendance_qs = Attendance.objects.filter(
                student__in=students,
                date__year=year,
                date__month=month
            ).select_related('student')
            attendance_map = {(att.student_id, att.date): att for att in attendance_qs}

    # ---- Build grid for template and calculate statistics ----
    grid = []
    marked_today = 0
    present_today = 0
    absent_today = 0
    leave_today = 0

    grid_unsorted = []
    for student in students:
        row_cells = []
        present_count = 0
        for d in date_list:
            cell = attendance_map.get((student.id, d))
            row_cells.append((d, cell))
            if d.weekday() != 6 and d not in holiday_dates and cell and cell.status == 'P':
                present_count += 1
            if d == today and cell:
                marked_today += 1
                if cell.status == 'P':
                    present_today += 1
                elif cell.status == 'A':
                    absent_today += 1
                elif cell.status == 'L':
                    leave_today += 1
        grid_unsorted.append({
            "student": student,
            "date_cells": row_cells,
            "present_count": present_count,
            "present_ratio": f"{present_count}/{total_working_days}"
        })
    # Sort grid by student ID ascending
    grid = sorted(grid_unsorted, key=lambda x: x["student"].id)

    if month == 1:
        prev_month_year = (12, year - 1)
    else:
        prev_month_year = (month - 1, year)
    if month == 12:
        next_month_year = (1, year + 1)
    else:
        next_month_year = (month + 1, year)

    context = {
        "student_class": student_class,
        "students": students,
        "date_list": date_list,
        "sundays": sundays,
        "holiday_dates": holiday_dates,
        "grid": grid,
        "month": month,
        "year": year,
        "today": today,
        "prev_month": prev_month_year,
        "next_month": next_month_year,
        "total_students": len(students),
        "marked_today": marked_today,
        "remaining_today": len(students) - marked_today,
        "month_name": calendar.month_name[month],
        "total_working_days": total_working_days,
        "prev_week_dates": prev_week_dates,
        "next_week_dates": next_week_dates,
        "total_present": present_today,
        "total_absent": absent_today,
        "total_leave": leave_today,
        "can_mark_attendance": can_mark_attendance,
    }
    return render(request, "attendanci/attendance_grid.html", context)


@login_required(login_url='/login/')
def export_attendance_monthwise(request, class_id):
    """
    Export attendance data for a class in an Excel file with:
    - Sheet1: Dashboard (improved monthly summary)
    - Sheet2: Month sheet (Student-wise attendance) with four extra columns after Student ID:
        Present Days | Absent Days | Leave Days | Present (%)
    """
    student_class = get_object_or_404(StudentClass, pk=class_id)

    # Get month/year from GET params or default to current month/year
    try:
        month = int(request.GET.get("month", datetime.today().month))
        year = int(request.GET.get("year", datetime.today().year))
        if not (1 <= month <= 12):
            month = datetime.today().month
        if not (2000 <= year <= 2100):
            year = datetime.today().year
    except (ValueError, TypeError):
        month = datetime.today().month
        year = datetime.today().year

    date_list = _month_date_list(year, month)
    students = list(_get_students_for_class(student_class))  # list() to allow len()
    # Attendance for the month
    attendance_qs = Attendance.objects.filter(
        student__in=students,
        date__year=year,
        date__month=month
    ).select_related('student')
    attendance_map = {(att.student_id, att.date): att for att in attendance_qs}

    today = date.today()

    # Working days (exclude Sundays)
    working_days_list = [d for d in date_list if d.weekday() != 6]
    total_working_days = len(working_days_list)
    total_days_in_month = len(date_list)

    # Build grid and compute per-student stats (present/absent/leave)
    grid = []
    # class totals across month (only working days counted)
    class_present_marks = 0
    class_absent_marks = 0
    class_leave_marks = 0

    student_stats = []  # list of (student, present_days, absent_days, leave_days, present_pct)

    marked_today = present_today = absent_today = leave_today = 0

    for student in students:
        row_cells = []
        present_days = 0
        absent_days = 0
        leave_days = 0

        for d in date_list:
            cell = attendance_map.get((student.id, d))
            row_cells.append((d, cell))

            # Today's summary (for dashboard "today" stats)
            if d == today and cell:
                marked_today += 1
                if cell.status == 'P':
                    present_today += 1
                elif cell.status == 'A':
                    absent_today += 1
                elif cell.status == 'L':
                    leave_today += 1

            # Count only on working days (exclude Sundays) for summary columns
            if d.weekday() != 6 and cell:
                if cell.status == 'P':
                    present_days += 1
                    class_present_marks += 1
                elif cell.status == 'A':
                    absent_days += 1
                    class_absent_marks += 1
                elif cell.status == 'L':
                    leave_days += 1
                    class_leave_marks += 1

        # percent relative to working days
        present_pct = round((present_days / total_working_days * 100) if total_working_days else 0.0, 2)
        student_stats.append((student, present_days, absent_days, leave_days, present_pct))

        grid.append({
            "student": student,
            "date_cells": row_cells,
            "present_days": present_days,
            "absent_days": absent_days,
            "leave_days": leave_days,
            "present_pct": present_pct
        })

    # Compute average class attendance rate for the month (based on working days)
    denom = total_working_days * len(students) if students else 0
    avg_attendance_rate = round((class_present_marks / denom * 100) if denom else 0.0, 2)

    # Best & worst students (by present_pct)
    sorted_by_pct = sorted(student_stats, key=lambda x: x[4], reverse=True)
    top_students = sorted_by_pct[:5] if sorted_by_pct else []
    bottom_students = sorted_by_pct[-5:] if sorted_by_pct else []

    wb = Workbook()

    # --- Styling helpers ---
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

    status_colors = {
        'P': PatternFill(start_color="92D050", end_color="92D050", fill_type="solid"),  # green
        'A': PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid"),  # red
        'L': PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")   # orange
    }

    # --- Sheet 1: Dashboard ---
    ws1 = wb.active
    ws1.title = "Dashboard"

    # Big title
    ws1.merge_cells("A1:D1")
    title_cell = ws1["A1"]
    title_cell.value = f"Attendance Dashboard — {student_class.name} ({calendar.month_name[month]} {year})"
    title_cell.font = Font(size=14, bold=True)
    title_cell.alignment = Alignment(horizontal="left", vertical="center")

    ws1.append([])

    # Summary table headers
    dashboard_headers = ["Metric", "Value"]
    start_row = ws1.max_row + 1
    ws1.append(dashboard_headers)
    for cell in ws1[start_row]:
        cell.font = bold_font
        cell.alignment = center_align
        cell.fill = header_fill
        cell.border = thin_border

    # Dashboard metrics: overall month view
    dashboard_data = [
        ["Month", f"{calendar.month_name[month]} {year}"],
        ["Total Students", len(students)],
        ["Total Days in Month", total_days_in_month],
        ["Working Days (excl. Sundays)", total_working_days],

    ]

    for row in dashboard_data:
        ws1.append(row)
        for idx, val in enumerate(row, start=1):
            cell = ws1.cell(row=ws1.max_row, column=idx)
            cell.alignment = center_align if idx == 2 else left_align
            cell.border = thin_border

    ws1.append([])

    # Add Top 5 and Bottom 5 students
    ws1.append(["Top Students (Best Attendance)", "Present Days", "Present (%)"])
    top_row = ws1.max_row
    for cell in ws1[top_row]:
        cell.font = bold_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center_align

    for s, p_d, a_d, l_d, pct in top_students:
        ws1.append([f"{s.first_name} {s.last_name}", p_d, pct])
        for col_idx in range(1, 4):
            cell = ws1.cell(row=ws1.max_row, column=col_idx)
            cell.border = thin_border
            cell.alignment = left_align if col_idx == 1 else center_align

    ws1.append([])
    ws1.append(["Bottom Students (Lowest Attendance)", "Present Days", "Present (%)"])
    bottom_row = ws1.max_row
    for cell in ws1[bottom_row]:
        cell.font = bold_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center_align

    for s, p_d, a_d, l_d, pct in bottom_students:
        ws1.append([f"{s.first_name} {s.last_name}", p_d, pct])
        for col_idx in range(1, 4):
            cell = ws1.cell(row=ws1.max_row, column=col_idx)
            cell.border = thin_border
            cell.alignment = left_align if col_idx == 1 else center_align

    # --- Sheet 2: Month Attendance ---
    ws2 = wb.create_sheet(title=f"{calendar.month_name[month]} {year}")

    # Build headers: Student Name, Student ID, Present Days, Absent Days, Leave Days, Present (%), <day columns>
    headers = ["Student Name", "Student ID", "Present Days", "Absent Days", "Leave Days", "Present (%)"] + [d.day for d in date_list]
    ws2.append(headers)
    for col_num, header in enumerate(headers, start=1):
        cell = ws2.cell(row=1, column=col_num)
        cell.font = bold_font
        cell.alignment = center_align
        cell.fill = header_fill
        cell.border = thin_border

    # Fill rows
    for row in grid:
        student = row['student']
        row_data = [
            f"{student.first_name} {student.last_name}",
            student.id,
            row['present_days'],
            row['absent_days'],
            row['leave_days'],
            f"{row['present_pct']}%"
        ]

        # append day-wise statuses
        for d, cell in row['date_cells']:
            status_val = cell.status if cell else ""
            row_data.append(status_val)

        ws2.append(row_data)

        # style cells and add fills for statuses
        for col_num, val in enumerate(row_data, start=1):
            cell_obj = ws2.cell(row=ws2.max_row, column=col_num)
            # align counts centered, name left
            if col_num <= 2:
                cell_obj.alignment = left_align
            elif 3 <= col_num <= 6:
                cell_obj.alignment = center_align
            else:
                cell_obj.alignment = center_align

            cell_obj.border = thin_border

            # Highlight today's column
            if col_num > 6:
                day_index = col_num - 7  # 0-based index into date_list
                if 0 <= day_index < len(date_list) and date_list[day_index] == today:
                    cell_obj.fill = PatternFill(start_color="FFEE08", end_color="FFEE08", fill_type="solid")

            # Color attendance statuses only in day columns
            if col_num > 6 and isinstance(val, str) and val in status_colors:
                cell_obj.fill = status_colors[val]

    # Adjust column widths for both sheets
    for ws in [ws1, ws2]:
        for col in ws.columns:
            try:
                max_length = max(len(str(cell.value)) if cell.value is not None else 0 for cell in col)
            except ValueError:
                max_length = 10
            col_letter = get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max_length + 4

    # Freeze header row for better navigation
    ws2.freeze_panes = ws2["A2"]

    # --- Prepare Excel response ---
    month_abbr = calendar.month_abbr[month]  # e.g., 'Sep'
    filename = f"Attendance_Report_{student_class.name}({month_abbr}-{year}).xlsx"
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    wb.save(response)
    return response

# --------------------------------------------------------------------------------------------------------------------------