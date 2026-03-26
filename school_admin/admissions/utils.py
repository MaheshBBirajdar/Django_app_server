from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment, Font
from datetime import date, timedelta
from academics.models import Festival, Holiday, Activity
from exams.models import ExamSchedule, Exam
from django.utils.timezone import now


def student_photo_path(instance, filename):
    return f'student_photos/{instance.first_name}_{instance.last_name}/{filename}'


def admission_document_path(instance, filename):
    return f'admission_documents/{instance.student.first_name}_{instance.student.last_name}/{filename}'


def picnic_photo_path(instance, filename):
    return f'picnic_photos/{instance.title}/{filename}'


def staff_photo_path(instance, filename):
    return f'staff_photos/{instance.first_name}_{instance.last_name}/{filename}'

def staff_documents(instance, filename):
    return f'staff_documents/{instance.first_name}_{instance.last_name}/{filename}'

def _auto_adjust(ws):
    """Auto-adjust column widths and wrap text, handle hyperlinks"""
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        is_hyperlink_col = False
        
        for cell in col:
            try:
                if cell.value:
                    val = str(cell.value)
                    max_length = max(max_length, len(val))
                    if isinstance(cell.value, str) and cell.value.startswith("=HYPERLINK"):
                        is_hyperlink_col = True
                        parts = cell.value.split('"')
                        if len(parts) >= 4:
                            display_text = parts[3]
                            max_length = max(max_length, len(display_text))
                        cell.style = "Hyperlink"
                    
                    if not cell.alignment.wrap_text:
                        cell.alignment = Alignment(wrap_text=True)

            except Exception:
                pass
        
        if is_hyperlink_col:
            ws.column_dimensions[col_letter].width = min(max_length + 3, 20)
        else:
            ws.column_dimensions[col_letter].width = max_length + 3



def get_upcoming_events(days=3):
    today = now().date()
    end_date = today + timedelta(days=days)

    holidays = Holiday.objects.filter(date__range=[today, end_date])
    festivals = Festival.objects.filter(date__range=[today, end_date])
    activities = Activity.objects.filter(conduct_date__range=[today, end_date])
    exams = Exam.objects.filter(start_date__lte=end_date, end_date__gte=today)
    exam_schedules = ExamSchedule.objects.filter(exam_date__range=[today, end_date])

    return {
        'holidays': holidays,
        'festivals': festivals,
        'activities': activities,
        'exams': exams,
        'exam_schedules': exam_schedules,
    }
