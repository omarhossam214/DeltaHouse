from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from multiselectfield import MultiSelectField


# ================================
# LISTING MODEL
# ================================
class Listing(models.Model):

    LISTING_TYPE_CHOICES = [
        ('rent', 'Rent'),
        ('sale', 'Sale'),
    ]

    CATEGORY_CHOICES = [
        ('apartment', 'Apartment'),
        ('basement', 'Basement'),
        ('roof', 'Roof'),
        ('duplex', 'Duplex'),
        ('triplex', 'Triplex'),
        ('penthouse', 'Penthouse'),
        ('floor', 'Floor'),
        ('building', 'Building'),
        ('tower', 'Tower'),
        ('villa', 'Villa'),
        ('ivilla', 'iVilla'),
        ('townhouse', 'Townhouse'),
        ('twin_house', 'Twin house'),
        ('palace', 'Palace'),
        ('hotel_room', 'Hotel room'),
        ('bungalow', 'Bungalow'),
        ('cabin', 'Cabin'),
        ('chalet', 'Chalet'),
        ('compound', 'Compound'),
        ('residential_land', 'Residential land'),
        ('village', 'Village'),
        ('complex', 'Complex'),
        ('hotel', 'Hotel'),
        ('others', 'Others'),
    ]

    HEADER_MEDIA_CHOICES = [
        ('carousel', 'carousel'),
        ('slider', 'slider'),
        ('background_image', 'background_image'),
    ]

    AMENITIES_CHOICES = [
        ('wifi', 'Wi-Fi'),
        ('pool', 'Pool'),
        ('security', 'Security'),
        ('laundry', 'Laundry Room'),
        ('kitchen', 'Equipped Kitchen'),
        ('ac', 'Air Conditioning'),
        ('parking', 'Parking'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('rejected', 'Rejected'),
        ('failed', 'Failed'),
        ('accepted', 'Accepted'),
    ]

    # ================================
    # BASIC INFO
    # ================================
    listing_title = models.CharField(max_length=100, null=True, blank=True)
    listing_type = models.CharField(max_length=10, null=True, blank=True)
    listing_price = models.PositiveIntegerField(null=True, blank=True)
    listing_category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, null=True, blank=True)
    keywords = models.CharField(max_length=100, null=True, blank=True)

    # ================================
    # LOCATION & CONTACT
    # ================================
    address = models.CharField(max_length=1000, null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)

    email_address = models.EmailField(null=True, blank=True)
    phone = models.CharField(max_length=50, null=True, blank=True)
    website = models.URLField(null=True, blank=True)

    # ================================
    # PROPERTY DETAILS
    # ================================
    header_media = models.CharField(max_length=20, choices=HEADER_MEDIA_CHOICES, null=True, blank=True)
    header_media_image = models.ImageField(upload_to="header_media_image/", null=True)

    area = models.PositiveIntegerField(null=True, blank=True)
    accomodation = models.PositiveIntegerField(null=True, blank=True)
    yard_size = models.PositiveIntegerField(null=True, blank=True)

    bedrooms = models.PositiveIntegerField(null=True, blank=True)
    bathrooms = models.PositiveIntegerField(null=True, blank=True)
    garage = models.PositiveIntegerField(null=True, blank=True)

    amenities = MultiSelectField(
        choices=AMENITIES_CHOICES,
        null=True,
        blank=True
    )

    details = models.TextField(null=True, blank=True)

    # ================================
    # MEDIA
    # ================================
    youtubeVideo = models.URLField(
        null=True,
        blank=True,
        help_text="YouTube video link for the property"
    )

    # ================================
    # STATUS
    # ================================
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )

    rejection_reason = models.TextField(
        null=True,
        blank=True,
        help_text="Provide reason if status is rejected"
    )

    created_at = models.DateTimeField(auto_now_add=True, null=True)
    last_modified = models.DateTimeField(auto_now=True, null=True)

    # ================================
    # RELATIONS
    # ================================
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='listings',
        null=True,
        blank=True
    )

    # ================================
    # UTILITIES
    # ================================
    def __str__(self):
        return self.listing_title or "Unnamed Listing"

    def clean(self):
        if self.status == "rejected" and not self.rejection_reason:
            raise ValidationError({
                "rejection_reason": "You must provide a reason when rejecting a listing."
            })
        super().clean()


# ================================
# PROPERTY DOCUMENTS (MULTI FILE)
# ================================
class PropertyDocument(models.Model):

    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    file = models.FileField(upload_to='property_documents/')

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Document for {self.listing}"


# ================================
# ROOMS
# ================================
class Room(models.Model):

    AMENITIES_CHOICES = [
        ('ac', 'Air Conditioner'),
        ('tv', 'TV'),
        ('ceramic_bath', 'Ceramic Bath'),
        ('microwave', 'Microwave'),
    ]

    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='rooms'
    )

    title = models.CharField(max_length=100, null=True, blank=True)
    additional_room = models.CharField(max_length=100, null=True, blank=True)
    details = models.TextField(null=True, blank=True)

    amenities = MultiSelectField(
        choices=AMENITIES_CHOICES,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.title or 'Room'} - {self.listing}"


# ================================
# ROOM IMAGES (MULTIPLE)
# ================================
class RoomImage(models.Model):

    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(upload_to="room_images/")

    def __str__(self):
        return f"Room Image - {self.room}"


# ================================
# HOUSE PLANS
# ================================
class HousePlan(models.Model):

    listing = models.ForeignKey(
        Listing,
        on_delete=models.CASCADE,
        related_name='house_plans'
    )

    title = models.CharField(max_length=100, null=True, blank=True)
    optional_info = models.CharField(max_length=100, null=True, blank=True)
    details = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.title or 'House Plan'} - {self.listing}"


# ================================
# HOUSE PLAN IMAGES (MULTIPLE)
# ================================
class HousePlanImage(models.Model):

    house_plan = models.ForeignKey(
        HousePlan,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(upload_to="house_plans/")

    def __str__(self):
        return f"House Plan Image - {self.house_plan}"
