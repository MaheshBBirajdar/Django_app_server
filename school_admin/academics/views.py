from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import FestivalForm, HolidayForm, ActivityForm, ParticipationForm
from django.contrib import messages
from .models import Festival, Holiday, Activity, Participation


# Create your views here.


@login_required(login_url='/login/')
def festival_list(request):
    """Displays a list of all festivals."""
    festivals = Festival.objects.all()
    return render(request, 'academics/festival_list.html', {'festivals': festivals})


@login_required(login_url='/login/')
def festival_create(request):
    """Creates a new festival."""
    if request.method == 'POST':
        form = FestivalForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('festival_list')
    else:
        form = FestivalForm()
    return render(request, 'academics/festival_form.html', {'form': form, 'page_title': 'Add New Festival'})


@login_required(login_url='/login/')
def festival_update(request, pk):
    """Updates an existing festival."""
    festival = get_object_or_404(Festival, pk=pk)
    if request.method == 'POST':
        form = FestivalForm(request.POST, instance=festival)
        if form.is_valid():
            form.save()
            return redirect('festival_list')
    else:
        form = FestivalForm(instance=festival)
    return render(request, 'academics/festival_form.html', {'form': form, 'page_title': 'Update Festival'})


@login_required(login_url='/login/')
def festival_delete(request, pk):
    """Deletes a festival."""
    festival = get_object_or_404(Festival, pk=pk)
    if request.method == 'POST':
        festival.delete()
        return redirect('festival_list')
    return render(request, 'academics/festival_delete.html', {'festival': festival})

# -----------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def holiday_list(request):
    """Displays a list of all holidays."""
    holidays = Holiday.objects.all().order_by('date')
    return render(request, 'academics/holiday_list.html', {'holidays': holidays})


@login_required(login_url='/login/')
def holiday_create(request):
    """Creates a new holiday."""
    if request.method == 'POST':
        form = HolidayForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('holiday_list')
    else:
        form = HolidayForm()
    return render(request, 'academics/holiday_form.html', {'form': form, 'page_title': 'Add New holiday'})


@login_required(login_url='/login/')
def holiday_update(request, pk):
    """Updates an existing holiday."""
    holiday = get_object_or_404(Holiday, pk=pk)
    if request.method == 'POST':
        form = HolidayForm(request.POST, instance=holiday)
        if form.is_valid():
            form.save()
            return redirect('holiday_list')
    else:
        form = HolidayForm(instance=holiday)
    return render(request, 'academics/holiday_form.html', {'form': form, 'page_title': 'Update holiday'})


@login_required(login_url='/login/')
def holiday_delete(request, pk):
    """Deletes a holiday."""
    holiday = get_object_or_404(Holiday, pk=pk)
    if request.method == 'POST':
        holiday.delete()
        return redirect('holiday_list')
    return render(request, 'academics/holiday_delete.html', {'holiday': holiday})

# -----------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def activity_list(request):
    activities = Activity.objects.all()
    return render(request, 'academics/activity_list.html', {'activities': activities})


@login_required(login_url='/login/')
def activity_create(request):
    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('activity_all')
    else:
        form = ActivityForm()
    return render(request, 'academics/activity_form.html', {'form': form, 'form_title': 'Create New Activity'})


@login_required(login_url='/login/')
def activity_update(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    if request.method == 'POST':
        form = ActivityForm(request.POST, instance=activity)
        if form.is_valid():
            form.save()
            return redirect('activity_all')
    else:
        form = ActivityForm(instance=activity)
    return render(request, 'academics/activity_form.html', {'form': form, 'form_title': 'Update Activity'})


@login_required(login_url='/login/')
def activity_delete(request, pk):
    activity = get_object_or_404(Activity, pk=pk)
    if request.method == 'POST':
        activity.delete()
        return redirect('activity_all')
    return render(request, 'academics/activity_delete.html', {'activity': activity})

# ------------------------------------------------------------------------------------------------------------------------

@login_required(login_url='/login/')
def participation_list(request):
    """
    Displays a list of all participations.
    """
    participations = Participation.objects.all().order_by('-registration_date')
    context = {
        'participations': participations
    }
    return render(request, 'academics/participation_list.html', context)


@login_required(login_url='/login/')
def add_participation(request):
    """
    Handles adding a new participation record.
    """
    if request.method == 'POST':
        form = ParticipationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Participant added successfully!')
            return redirect('participation_list')
        else:
            messages.error(request, 'Failed to add participation. A record may already exist.')
    else:
        form = ParticipationForm()
    
    context = {
        'form': form
    }
    return render(request, 'academics/participation_form.html', context)


@login_required(login_url='/login/')
def cancel_participation(request, participation_id):
    """
    Handles canceling a participation record.
    """
    participation = get_object_or_404(Participation, id=participation_id)
    
    if request.method == 'POST':
        if participation.status == 'Registered':
            participation.status = 'Cancelled'
            participation.save()
            messages.success(request, 'Participation cancelled successfully.')
        else:
            messages.error(request, f'Cannot cancel. Status is already "{participation.status}".')
        
        return redirect('participation_list')
    
    return render(request, 'academics/participation_cancel.html', {'participation': participation})

# -----------------------------------------------------------------------------------------------------------------------

