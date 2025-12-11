# models.py
from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    agency = models.CharField(max_length=255, blank=True, null=True)
    agency_address = models.CharField(max_length=255, blank=True, null=True)
    job_title = models.CharField(max_length=255, blank=True, null=True)
    experience = models.PositiveIntegerField(blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    gender = models.CharField(max_length=20, blank=True, null=True)
    purpose = models.CharField(max_length=20, blank=True, null=True)
    website = models.URLField(max_length=255, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    LinkedIn = models.URLField(blank=True, null=True)
    YouTube = models.URLField(blank=True, null=True)
    TikTok = models.URLField(blank=True, null=True)
    profile_photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    cover_photo   = models.ImageField(upload_to="cover_photos/", blank=True, null=True)
    
    def __str__(self):
        return self.user.username