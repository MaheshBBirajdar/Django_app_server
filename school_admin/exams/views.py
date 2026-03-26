from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Exam
from admissions.models import StudentClass
from django.contrib import messages
from subjects.models import Subject
from .forms import ExamForm, get_exam_schedule_formset
from classes.models import StudentClass
from notifications.utils import send_exam_email



@login_required(login_url='/login/')
def exam_dashboard(request):
    classes = StudentClass.objects.all().order_by('name')
    return render(request, 'exams/exam_dashboard.html', {'classes': classes})


@login_required(login_url='/login/')
def class_exams(request, class_id):
    student_class = get_object_or_404(StudentClass, id=class_id)
    exams = student_class.exams.all().prefetch_related('schedules__subject')
    return render(request, 'exams/exam_classes.html', {
        'student_class': student_class, 
        'exams': exams
    })



@login_required(login_url='/login/')
def class_exams(request, class_id):
    student_class = get_object_or_404(StudentClass, id=class_id)
    exams = student_class.exams.all().prefetch_related('schedules__subject')
    return render(request, 'exams/exam_classes.html', {
        'student_class': student_class, 
        'exams': exams
    })


@login_required
def exam_create(request):
    class_id = request.GET.get('class')
    # Assuming StudentClass is available
    student_class = get_object_or_404(StudentClass, id=class_id)

    if request.method == 'POST':
        exam_form = ExamForm(request.POST)
        # The extra count is now determined inside get_exam_schedule_formset for POST/non-POST
        formset = get_exam_schedule_formset(student_class=student_class, data=request.POST) 

        if exam_form.is_valid() and formset.is_valid():
            exam = exam_form.save(commit=False)
            exam.student_class = student_class
            exam.created_by = request.user
            exam.save()

            schedules = formset.save(commit=False)
            for schedule in schedules:
                schedule.exam = exam
                schedule.save()

            # Handle deleted schedules
            for schedule in formset.deleted_objects:
                schedule.delete()

            # Check if all subjects are scheduled (existing logic)
            subjects = Subject.objects.filter(student_class=student_class)
            scheduled_subjects = exam.schedules.values_list("subject_id", flat=True)
            if subjects.exists() and set(subjects.values_list("id", flat=True)) <= set(scheduled_subjects):
                send_exam_email('created', exam=exam)
                messages.success(request, "Exam & schedules created successfully. Notification sent.")
                print("Email sent for exam creation.")
            else:
                messages.warning(request, "Exam created but not all subjects scheduled yet. No email sent.")

            # Assuming 'exam_detail' is a valid URL
            return redirect('exam_detail', exam.id)
    else:
        exam_form = ExamForm()
        # The extra forms are automatically added based on subject count inside the function
        formset = get_exam_schedule_formset(student_class=student_class) 

    return render(request, 'exams/exam_form.html', {
        'exam_form': exam_form,
        'formset': formset,
        'student_class': student_class,
        'subjects': Subject.objects.filter(student_class=student_class)
    })


@login_required
def exam_edit(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    student_class = exam.student_class

    if request.method == 'POST':
        exam_form = ExamForm(request.POST, instance=exam)
        formset = get_exam_schedule_formset(
            student_class=student_class,
            instance=exam,
            data=request.POST
        )

        if exam_form.is_valid() and formset.is_valid():
            exam_form.save()

            # Save or update schedules
            schedules = formset.save(commit=False)
            for schedule in schedules:
                schedule.exam = exam
                schedule.save()

            # Delete removed schedules
            deleted_count = len(formset.deleted_objects)
            for schedule in formset.deleted_objects:
                schedule.delete()

            # Check if all subjects are scheduled
            subjects = Subject.objects.filter(student_class=student_class)
            scheduled_subjects = exam.schedules.values_list("subject_id", flat=True)
            if subjects.exists() and set(subjects.values_list("id", flat=True)) <= set(scheduled_subjects):
                send_exam_email('updated', exam=exam)
                messages.success(
                    request,
                    f"Exam and schedules updated successfully. {deleted_count} old schedule(s) removed. Notification sent."
                )
            else:
                messages.warning(
                    request,
                    f"Exam updated. {deleted_count} schedule(s) removed. Not all subjects are scheduled yet, so no email sent."
                )

            return redirect('exam_detail', exam.id)
    else:
        exam_form = ExamForm(instance=exam)
        formset = get_exam_schedule_formset(student_class=student_class, instance=exam)

    return render(request, 'exams/exam_form.html', {
        'exam_form': exam_form,
        'formset': formset,
        'student_class': student_class,
        'subjects': Subject.objects.filter(student_class=student_class),
        'is_edit': True
    })


@login_required
def exam_detail(request, exam_id):
    exam = get_object_or_404(
        Exam.objects.prefetch_related('schedules__subject', 'student_class'),
        id=exam_id
    )

    schedules = exam.schedules.all().select_related('subject')

    # Check if all subjects are scheduled
    subjects = Subject.objects.filter(student_class=exam.student_class)
    all_scheduled = set(subjects.values_list("id", flat=True)) <= set(
        exam.schedules.values_list("subject_id", flat=True)
    )

    return render(request, 'exams/exam_detail.html', {
        'exam': exam,
        'schedules': schedules,
        'all_scheduled': all_scheduled,
        'subjects': subjects,
    })


@login_required
def exam_delete(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    class_id = exam.student_class.id

    if request.method == "POST":
        exam_title = exam.title
        schedule_count = exam.schedules.count()  # Count related schedules before deleting
        exam.delete()  # Cascades to ExamSchedule because of on_delete=models.CASCADE

        messages.success(
            request,
            f"Exam '{exam_title}' deleted successfully along with its {schedule_count} related schedule(s)."
        )
        return redirect('class_exams', class_id=class_id)

    return render(request, 'exams/exam_confirm_delete.html', {'exam': exam})


