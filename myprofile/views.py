from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from userProfile.models import UserProfile
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash


@login_required
def index(request):
    user = request.user
    return render(request, 'dashboard-myprofile.html', {'user': user})

@login_required
def update_profile(request):
    if request.method == 'POST':
        user = request.user
        profile = user.profile

        # -----------------
        # User basic fields
        # -----------------
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.save()

        # -----------------
        # Profile text fields
        # -----------------
        profile.phone = request.POST.get('phone')
        profile.address = request.POST.get('address')
        profile.agency = request.POST.get('agency')
        profile.agency_address = request.POST.get('agency_address')
        profile.job_title = request.POST.get('job_title')
        profile.experience = request.POST.get('experience') or None
        profile.website = request.POST.get('website')
        profile.notes = request.POST.get('notes')

        # -----------------
        # Resume Upload + Validation
        # -----------------
        resume = request.FILES.get('resume')

        if resume:
            ALLOWED_EXTENSIONS = ('.pdf', '.doc', '.docx')
            ALLOWED_MIME_TYPES = (
                "application/pdf",
                "application/msword",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

            # ✅ Extension check
            if not resume.name.lower().endswith(ALLOWED_EXTENSIONS):
                messages.error(request, "❌ MyProfile: Only PDF, DOC, or DOCX files are allowed.")
                return redirect('myprofile')

            # ✅ MIME type check
            if resume.content_type not in ALLOWED_MIME_TYPES:
                messages.error(request, "❌ MyProfile: Invalid file type. Please upload a PDF, DOC, or DOCX file.")
                return redirect('myprofile')

            # ✅ Size check (5MB max)
            if resume.size > 5 * 1024 * 1024:
                messages.error(request, "❌ MyProfile: Resume file must be smaller than 5MB.")
                return redirect('myprofile')

            # ✅ Save file
            profile.resume = resume

        # -----------------
        # Save Profile
        # -----------------
        profile.save()

        messages.success(request, "✅ Profile updated successfully.")
        return redirect('myprofile')

    # Fallback
    return redirect('myprofile')


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Prevent logout
            messages.success(request, '✅ Your password was changed successfully.')
            return redirect('myprofile')
        else:
            print("❌ Password change failed. Errors:")
            for field, errors in form.errors.items():
                print(f"{field}: {', '.join(errors)}")

            messages.error(request, (f"{field}: {', '.join(errors)}"))
    return redirect('myprofile')



@login_required
def update_social_links(request):
    if request.method == 'POST':
        linkedin = request.POST.get('linkedin')
        youtube = request.POST.get('youtube')
        tiktok = request.POST.get('tiktok')

        # Save these in the UserProfile model
        profile = request.user.profile
        profile.LinkedIn = linkedin
        profile.YouTube = youtube
        profile.TikTok = tiktok
        profile.save()

        messages.success(request, " ✅ Social links updated successfully.")
        return redirect('myprofile')
    


@login_required
def update_profile_images(request):
    if request.method == "POST":
        profile = request.user.profile

        profile_photo = request.FILES.get("profile_photo")
        cover_photo   = request.FILES.get("cover_photo")

        # Allowed mime types
        ALLOWED_TYPES = ["image/jpeg", "image/png", "image/webp"]

        # ---- Profile Photo ----
        if profile_photo:
            if profile_photo.content_type not in ALLOWED_TYPES:
                messages.error(request, "❌ Profile photo must be JPG, PNG, or WEBP.")
                return redirect("myprofile")

            if profile_photo.size > 5 * 1024 * 1024:
                messages.error(request, "❌ Profile photo must be under 5MB.")
                return redirect("myprofile")

            profile.profile_photo = profile_photo

        # ---- Cover Photo ----
        if cover_photo:
            if cover_photo.content_type not in ALLOWED_TYPES:
                messages.error(request, "❌ Cover photo must be JPG, PNG, or WEBP.")
                return redirect("myprofile")

            if cover_photo.size > 8 * 1024 * 1024:
                messages.error(request, "❌ Cover photo must be under 8MB.")
                return redirect("myprofile")

            profile.cover_photo = cover_photo

        profile.save()

        messages.success(request, "✅ Profile images updated successfully.")
        return redirect("myprofile")

    return redirect("myprofile")