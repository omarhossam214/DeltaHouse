from django.urls import path
from . import views



urlpatterns=[
    path('create-listing/', views.create_listing, name='create_listing'),
    path("api/reverse-geocode/", views.reverse_geocode, name="reverse_geocode"),

]