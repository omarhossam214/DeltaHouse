from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required

from .models import UserProfile

from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
import re
import requests

@login_required(login_url='index')
def userProfile_View(request):

    return render(request, 'dashboard-add-listing.html')


@csrf_protect
@require_http_methods(["POST"])
def check_email(request):
    """Lightweight endpoint to check if email exists - for real-time validation"""
    email = request.POST.get('email', '').strip().lower()
    
    if not email:
        return JsonResponse({'exists': False})
    
    exists = User.objects.filter(username=email).exists()
    return JsonResponse({'exists': exists})



@csrf_protect
@require_http_methods(["POST"])
def register_user(request):
    """Optimized registration with atomic transaction"""
    
    try:
        # Get and sanitize POST data
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        country_code = request.POST.get('country_code', '+20')
        phone = request.POST.get('phone', '').strip()
        gender = request.POST.get('gender', '')
        purpose = request.POST.get('purpose', '')
        agree = request.POST.get('check')

        # Server-side validation
        errors = []

        # Validate names
        if len(first_name) < 2:
            errors.append('First name must be at least 2 characters')
        if len(last_name) < 2:
            errors.append('Last name must be at least 2 characters')

        # Validate email
        try:
            validate_email(email)
        except ValidationError:
            errors.append('Invalid email address')

        # Check if user exists
        if User.objects.filter(username=email).exists():
            return JsonResponse({
                'status': 'exists',
                'message': 'An account with this email already exists. Please login.'
            })

        # Validate phone
        phone_digits = re.sub(r'\D', '', phone)
        if len(phone_digits) < 9 or len(phone_digits) > 15:
            errors.append('Phone number must be between 9-15 digits')

        # Validate password
        if len(password) < 8:
            errors.append('Password must be at least 8 characters')

        if password != confirm_password:
            errors.append('Passwords do not match')

        # Validate required fields
        if not gender:
            errors.append('Gender is required')
        if not purpose:
            errors.append('Purpose is required')
        if not agree:
            errors.append('You must agree to the Terms and Conditions')

        # Return validation errors
        if errors:
            return JsonResponse({
                'status': 'error',
                'message': ' | '.join(errors)
            })

        # Create user and profile in atomic transaction
        with transaction.atomic():
            # Create user
            full_name = f"{first_name} {last_name}".strip()
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            # Create or update profile
            from .models import UserProfile  # Import your UserProfile model
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.phone = f"{country_code}{phone_digits}"
            profile.gender = gender
            profile.purpose = purpose
            profile.save()

        # Auto-login the user
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            
            return JsonResponse({
                'status': 'success',
                'message': 'Registration successful! Redirecting...',
                'redirect': '/'  # Change to your desired redirect URL
            })
        else:
            return JsonResponse({
                'status': 'error',
                'message': 'Registration successful but auto-login failed. Please login manually.'
            })

    except Exception as e:
        # Log the error for debugging
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Registration error: {str(e)}")
        
        return JsonResponse({
            'status': 'error',
            'message': 'An unexpected error occurred. Please try again.'
        })
    

def login_user(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        errors = {}

        if not email:
            errors['email'] = 'Email or Username is required.'
        if not password:
            errors['password'] = 'Password is required.'

        if errors:
            return JsonResponse({'status': 'error', 'errors': errors})

        # Authenticate by email (assuming username is email during registration)
        user = authenticate(request, username=email, password=password)
        
        if user:
            login(request, user)
            return JsonResponse({'status': 'success', 'message': 'Login successful!'})
        else:
            return JsonResponse({'status': 'invalid', 'message': 'Invalid credentials, please try again.'})

    return JsonResponse({'status': 'error', 'message': 'Invalid request'})








def logout_user(request):
    logout(request)
    return redirect('index') 
