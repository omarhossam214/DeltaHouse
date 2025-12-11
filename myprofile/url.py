from django.urls import path
from . import views




urlpatterns=[
    path('myprofile',views.index,name='myprofile'),
    path('update-profile/',views.update_profile, name='update_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('update-social-links/', views.update_social_links, name='update_social_links'),
    path('update-images/', views.update_profile_images, name='update_profile_images'),
]