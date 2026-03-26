from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import SyllabusForm, SubjectForm
from django.contrib import messages
from .models import Syllabus, Subject
from admissions.models import StudentClass
from django.db import IntegrityError

# Create your views here.



@login_required(login_url='/login/')
def subject_create(request, class_id=None):
    initial = {}
    if class_id:
        initial['student_class'] = get_object_or_404(StudentClass, id=class_id)

    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            try:
                subject = form.save()
                messages.success(request, "Subject added.")
                return redirect('class_detail', class_id=subject.student_class.id)
            except IntegrityError:
                form.add_error(None, "This subject already exists for the selected class.")
    else:
        form = SubjectForm(initial=initial)

    # pass class_id explicitly to template
    return render(request, 'subjects/subject_form.html', {
        'form': form,
        'class_id': class_id or (initial.get('student_class').id if initial.get('student_class') else None),
        'initial_class': initial.get('student_class')
    })



@login_required(login_url='/login/')
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    class_id = subject.student_class.id  # ✅ pass class_id

    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Subject updated.")
                return redirect('class_detail', class_id=class_id)
            except IntegrityError:
                form.add_error(None, "A subject with this name already exists for the class.")
    else:
        form = SubjectForm(instance=subject)

    return render(request, 'subjects/subject_form.html', {
        'form': form,
        'subject': subject,
        'class_id': class_id  # ✅ needed for Cancel button
    })



@login_required(login_url='/login/')
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    class_id = subject.student_class.id
    if request.method == 'POST':
        subject.delete()
        messages.success(request, "Subject deleted.")
        return redirect('class_detail', class_id=class_id)
    return render(request, 'subjects/confirm_delete.html', {'object': subject, 'type': 'subject'})


# ---------------- Syllabus CRUD ----------------

@login_required(login_url='/login/')
def syllabus_dashboard(request):
    classes = StudentClass.objects.all().order_by("name")
    return render(request, "subjects/syllabus_dashboard.html", {"classes": classes})

@login_required(login_url='/login/')
def class_detail(request, class_id):
    """
    Show all subjects for the class and their syllabi.
    Provide options to add subject and add syllabus (preselect class)
    """
    student_class = get_object_or_404(StudentClass, id=class_id)
    subjects = student_class.subjects.all().prefetch_related('syllabi')

    return render(request, 'subjects/syllabus_class_detail.html', {
        'student_class': student_class,
        'subjects': subjects,
    })


@login_required(login_url='/login/')
def syllabus_create(request):
    """
    Accept optional GET params:
      - class (class id to preselect)
      - subject (subject id to preselect)
    If user selects class in the form, page reloads (no AJAX) and subjects list will be filtered.
    """
    class_id = request.GET.get('class') or request.POST.get('student_class')
    subject_id = request.GET.get('subject') or request.POST.get('subject')

    kwargs = {}
    if class_id:
        kwargs['initial_class'] = class_id
    if subject_id:
        kwargs['initial_subject'] = subject_id

    if request.method == 'POST':
        form = SyllabusForm(request.POST, request.FILES, **kwargs)
        # Make sure we also set student_class initial so subjects are populated when form invalid and re-rendered
        # Student_class is not part of model, so we can read it from form data for redirect/next steps.
        if form.is_valid():
            syllabus = form.save(commit=False)
            syllabus.created_by = request.user
            syllabus.save()
            messages.success(request, "Syllabus added.")
            # redirect to the class detail
            return redirect('class_detail', class_id=syllabus.subject.student_class.id)
    else:
        form = SyllabusForm(**kwargs)

    return render(request, 'subjects/syllabus_form.html', {'form': form, 'class_id': class_id})


@login_required(login_url='/login/')
def syllabus_edit(request, pk):
    syllabus = get_object_or_404(Syllabus, pk=pk)
    class_id = syllabus.subject.student_class.id  # fix: pass class_id to template
    kwargs = {'initial_class': class_id, 'initial_subject': syllabus.subject.id}

    if request.method == 'POST':
        form = SyllabusForm(request.POST, request.FILES, instance=syllabus, **kwargs)
        if form.is_valid():
            form.save()
            messages.success(request, "Syllabus updated.")
            return redirect('class_detail', class_id=class_id)
    else:
        form = SyllabusForm(instance=syllabus, **kwargs)

    return render(request, 'subjects/syllabus_form.html', {
        'form': form,
        'syllabus': syllabus,
        'class_id': class_id  # ✅ pass class_id to template
    })



@login_required(login_url='/login/')
def syllabus_delete(request, pk):
    syllabus = get_object_or_404(Syllabus, pk=pk)
    class_id = syllabus.subject.student_class.id  # ✅ pass class_id

    if request.method == 'POST':
        syllabus.delete()
        messages.success(request, "Syllabus deleted.")
        return redirect('class_detail', class_id=class_id)

    return render(request, 'subjects/confirm_delete.html', {
        'object': syllabus,
        'type': 'syllabus',
        'class_id': class_id  # ✅ pass class_id to template
    })



@login_required(login_url='/login/')
def syllabus_detail(request, pk):
    syllabus = get_object_or_404(Syllabus, pk=pk)
    return render(request, 'subjects/syllabus_detail.html', {'syllabus': syllabus})

# --------------------------------------------------------------------------------------------------------------------------