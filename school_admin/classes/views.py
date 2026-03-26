from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import StudentClassForm
from admissions.forms import FeeStructureForm
from django.contrib import messages
from .models import StudentClass
from admissions.models import FeeStructure

# Create your views here.


@login_required(login_url='/login/')
def add_classes(request):
    """
    Allows a superuser to add new classes and view a list of existing ones.
    """
    if not request.user.is_superuser:
        messages.error(request, "You do not have permission to access this page.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = StudentClassForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"The class '{form.cleaned_data['name']}' has been added successfully.")
            return redirect('view_all_classes')
    else:
        form = StudentClassForm()

    classes = StudentClass.objects.all().order_by('name')

    context = {
        'form': form,
        'classes': classes
    }
    return render(request, 'classes/add_classes.html', context)


@login_required(login_url='/login/')
def view_all_classes(request):
    """
    Displays a list of all existing student classes, ordered by a custom sequence.
    """
    # Define the custom class sequence
    class_sequence = ['Playgroup', 'Nursery', 'LKG', 'UKG'] + [
        'First', 'Second', 'Third', 'Fourth', 'Fifth', 
        'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 
        'Elevanth', 'Twelth'
    ]
    
    all_classes = StudentClass.objects.all()
    fees = FeeStructure.objects.all()
    
    class_dict = {cls.name.lower(): cls for cls in all_classes}
    sorted_classes = []
    for name in class_sequence:
        if name.lower() in class_dict:
            sorted_classes.append(class_dict[name.lower()])

    context = {
        'classes': sorted_classes,
        'fees': fees
    }
    return render(request, 'classes/classes_list.html', context)


@login_required(login_url='/login/')
def edit_class(request, pk):
    """
    Handles editing a StudentClass and its associated FeeStructure.
    """
    student_class = get_object_or_404(StudentClass, pk=pk)
    fee_structure, created = FeeStructure.objects.get_or_create(student_class=student_class)
    
    if request.method == 'POST':
        # class_form = StudentClassForm(request.POST, instance=student_class)
        fee_form = FeeStructureForm(request.POST, instance=fee_structure)
        
        if fee_form.is_valid():
            # class_form.save()
            fee_form.save()
            messages.success(request, f"The class '{student_class}' has been updated successfully.")
            return redirect('view_all_classes')
    else:
        # class_form = StudentClassForm(instance=student_class)
        fee_form = FeeStructureForm(instance=fee_structure)

    context = {
        # 'class_form': class_form,
        'fee_form': fee_form,
        'student_class': student_class,
    }
    return render(request, 'classes/edit_class.html', context)


@login_required(login_url='/login/')
def delete_class(request, pk):
    """
    Handles deleting a StudentClass and its associated FeeStructure.
    """
    student_class = get_object_or_404(StudentClass, pk=pk)
    
    if request.method == 'POST':
        student_class.delete()
        messages.success(request, f"The class '{student_class}' has been deleted successfully.")
        return redirect('view_all_classes')
    
    context = {
        'student_class': student_class,
    }
    return render(request, 'classes/delete_class.html', context)