from django.urls import path
from . import views



urlpatterns=[
    path('userProfile/', views.userProfile_View, name='userProfile'),
    path('register/', views.register_user, name='register'),
    path('check-email/', views.check_email, name='check_email'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout')
]