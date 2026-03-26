from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import PicnicPhotoForm
from django.contrib import messages
from .models import PicnicPhoto
from collections import defaultdict


# Create your views here.


@login_required(login_url='/login/')
def upload_picnic_photo(request):
    if request.method == 'POST':
        form = PicnicPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save()
            messages.success(request, 'Photo uploaded successfully!')
            return redirect('picnic_gallery') 
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PicnicPhotoForm()
    
    return render(request, 'picnic_trips/picnic_photos_upload.html', {'form': form})


@login_required(login_url='/login/')
def view_photos(request):
    photos = PicnicPhoto.objects.all().order_by("-uploaded_at")
    grouped_photos = defaultdict(list) 

    for photo in photos:
        title = photo.title if photo.title else "Untitled"
        grouped_photos[title].append(photo)

    # Convert to regular dict and sort by title
    grouped_photos = dict(sorted(grouped_photos.items()))
    
    # Calculate total photo count
    total_photos = sum(len(photo_list) for photo_list in grouped_photos.values())

    context = {
        'grouped_photos': grouped_photos,
        'total_photos': total_photos,
        'total_groups': len(grouped_photos)
    }

    return render(request, "picnic_trips/picnic_photos.html", context)

# -----------------------------------------------------------------------------------------------------------------------