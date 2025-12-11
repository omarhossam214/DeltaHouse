# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile

# Create an inline admin descriptor for UserProfile model
# which acts a bit like a singleton
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'
    fields = (
        'phone', 'address', 'agency', 'agency_address', 'job_title', 
        'experience', 'resume', 'gender', 'purpose', 'website', 
        'notes', 'LinkedIn', 'YouTube', 'TikTok'
    )

# Define a new User admin
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    list_select_related = ('profile',)  # optimize queries

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
