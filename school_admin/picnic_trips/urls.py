from django.urls import path
from picnic_trips import views

urlpatterns = [

    path("picnic/photo/upload/", views.upload_picnic_photo, name="picnic_photos_upload"),
    path("picnic/photo/gallery/", views.view_photos, name="picnic_gallery"),

]
