from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Listing, PropertyDocument, Room, RoomImage, HousePlan, HousePlanImage

# ================================
# INLINES FOR NESTED EDITING
# ================================

class PropertyDocumentInline(admin.TabularInline):
    model = PropertyDocument
    extra = 1
    fields = ['file', 'uploaded_at']
    readonly_fields = ['uploaded_at']


class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 1
    fields = ['image', 'preview']
    readonly_fields = ['preview']

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="100" style="border-radius: 5px;"/>',
                obj.image.url
            )
        return "No image"
    preview.short_description = "Preview"


class RoomInline(admin.TabularInline):
    model = Room
    extra = 1
    fields = ['title', 'additional_room', 'amenities']


class HousePlanImageInline(admin.TabularInline):
    model = HousePlanImage
    extra = 1
    fields = ['image', 'preview']
    readonly_fields = ['preview']

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="100" style="border-radius: 5px;"/>',
                obj.image.url
            )
        return "No image"
    preview.short_description = "Preview"


class HousePlanInline(admin.TabularInline):
    model = HousePlan
    extra = 1
    fields = ['title', 'optional_info']


# ================================
# CUSTOM FILTERS
# ================================

class StatusFilter(admin.SimpleListFilter):
    title = 'Status'
    parameter_name = 'status'

    def lookups(self, request, model_admin):
        return Listing.STATUS_CHOICES

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(status=self.value())
        return queryset


class ListingTypeFilter(admin.SimpleListFilter):
    title = 'Listing Type'
    parameter_name = 'listing_type'

    def lookups(self, request, model_admin):
        return Listing.LISTING_TYPE_CHOICES

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(listing_type=self.value())
        return queryset


class CategoryFilter(admin.SimpleListFilter):
    title = 'Category'
    parameter_name = 'listing_category'

    def lookups(self, request, model_admin):
        return Listing.CATEGORY_CHOICES

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(listing_category=self.value())
        return queryset


# ================================
# ROOM ADMIN
# ================================

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['title', 'listing', 'additional_room', 'amenities_display']
    list_filter = ['listing']
    search_fields = ['title', 'listing__listing_title']
    inlines = [RoomImageInline]
    fieldsets = (
        ('Basic Info', {
            'fields': ('listing', 'title', 'additional_room')
        }),
        ('Details', {
            'fields': ('details', 'amenities')
        }),
    )

    def amenities_display(self, obj):
        return ', '.join(obj.amenities) if obj.amenities else "—"
    amenities_display.short_description = "Amenities"


# ================================
# HOUSE PLAN ADMIN
# ================================

@admin.register(HousePlan)
class HousePlanAdmin(admin.ModelAdmin):
    list_display = ['title', 'listing', 'optional_info']
    list_filter = ['listing']
    search_fields = ['title', 'listing__listing_title']
    inlines = [HousePlanImageInline]
    fieldsets = (
        ('Basic Info', {
            'fields': ('listing', 'title', 'optional_info')
        }),
        ('Details', {
            'fields': ('details',)
        }),
    )


# ================================
# PROPERTY DOCUMENT ADMIN
# ================================

@admin.register(PropertyDocument)
class PropertyDocumentAdmin(admin.ModelAdmin):
    list_display = ['listing', 'file', 'uploaded_at', 'file_link']
    list_filter = ['uploaded_at', 'listing']
    search_fields = ['listing__listing_title']
    readonly_fields = ['uploaded_at']
    fieldsets = (
        ('Document Info', {
            'fields': ('listing', 'file', 'uploaded_at')
        }),
    )

    def file_link(self, obj):
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank">Download</a>',
                obj.file.url
            )
        return "—"
    file_link.short_description = "Link"


# ================================
# LISTING ADMIN (MAIN)
# ================================

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = [
        'listing_title',
        'status_badge',
        'listing_type',
        'listing_category',
        'listing_price',
        'user',
        'created_at',
        'quick_actions'
    ]
    
    list_filter = [
        StatusFilter,
        ListingTypeFilter,
        CategoryFilter,
        'created_at',
        'last_modified',
    ]
    
    search_fields = [
        'listing_title',
        'user__username',
        'city',
        'address',
        'keywords'
    ]
    
    readonly_fields = [
        'created_at',
        'last_modified',
        'location_map',
        'preview_video'
    ]
    
    inlines = [
        PropertyDocumentInline,
        RoomInline,
        HousePlanInline
    ]
    fieldsets = (
    ('Status', {
        'fields': ('status', 'rejection_reason')
    }),
    ('Basic Information', {
        'fields': ('listing_title', 'listing_type', 'listing_category', 'listing_price')
    }),
    ('Location & Contact', {
        'fields': (
            'address',
            'city',
            'longitude',
            'latitude',
            'location_map',
            'email_address',
            'phone',
            'website'
        ),
        'classes': ('collapse',)
    }),

    # Media BEFORE Property Details
    ('Media', {
        'fields': ('header_media', 'header_media_image'),
        'classes': ('collapse',)
    }),

    ('Property Details', {
        'fields': (
            'area',
            'accomodation',
            'yard_size',
            'bedrooms',
            'bathrooms',
            'garage',
            'amenities',
            'details'
        ),
        'classes': ('collapse',)
    }),

    ('Additional Information', {
        'fields': ('keywords', 'user'),
        'classes': ('collapse',)
    }),
    ('Timestamps', {
        'fields': ('created_at', 'last_modified'),
        'classes': ('collapse',)
    }),
)

    
    actions = ['mark_as_accepted', 'mark_as_rejected', 'mark_as_pending']
    
    def status_badge(self, obj):
        """Display status with color coding"""
        colors = {
            'pending': '#FFA500',
            'accepted': '#28a745',
            'rejected': '#dc3545',
            'failed': '#6c757d',
        }
        color = colors.get(obj.status, '#gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def location_map(self, obj):
        """Display map preview if coordinates exist"""
        if obj.latitude and obj.longitude:
            return format_html(
                '<a href="https://www.google.com/maps?q={},{}" target="_blank">'
                'View on Google Maps</a>',
                obj.latitude,
                obj.longitude
            )
        return "No coordinates provided"
    location_map.short_description = "Location"
    
    def preview_video(self, obj):
        """Display YouTube video preview"""
        if obj.youtubeVideo:
            video_id = obj.youtubeVideo.split('v=')[-1]
            return format_html(
                '<iframe width="400" height="225" src="https://www.youtube.com/embed/{}" '
                'frameborder="0" allowfullscreen></iframe>',
                video_id
            )
        return "No video provided"
    preview_video.short_description = "Video Preview"
    
    def quick_actions(self, obj):
        """Quick action buttons"""
        approve_url = f"javascript:if(confirm('Approve this listing?')) location.reload();"
        reject_url = f"javascript:if(confirm('Reject this listing?')) location.reload();"
        
        buttons = format_html(
            '<a class="button" href="#" style="background-color: #28a745; margin-right: 5px;">✓ Approve</a>'
            '<a class="button" href="#" style="background-color: #dc3545;">✗ Reject</a>'
        )
        return buttons
    quick_actions.short_description = "Actions"
    
    def mark_as_accepted(self, request, queryset):
        """Bulk action to mark listings as accepted"""
        updated = queryset.update(status='accepted')
        self.message_user(request, f"{updated} listing(s) marked as accepted.")
    mark_as_accepted.short_description = "✓ Mark selected as Accepted"
    
    def mark_as_rejected(self, request, queryset):
        """Bulk action to mark listings as rejected"""
        updated = queryset.update(status='rejected')
        self.message_user(request, f"{updated} listing(s) marked as rejected.")
    mark_as_rejected.short_description = "✗ Mark selected as Rejected"
    
    def mark_as_pending(self, request, queryset):
        """Bulk action to mark listings as pending"""
        updated = queryset.update(status='pending')
        self.message_user(request, f"{updated} listing(s) marked as pending.")
    mark_as_pending.short_description = "⏳ Mark selected as Pending"
    
    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('user')
    
    class Media:
        css = {
            'all': ('admin/css/custom.css',)
        }


# ================================
# UNREGISTERED MODELS (Managed via inlines)
# ================================
# RoomImage and HousePlanImage are managed through inlines above
# Register them separately if you need individual admin pages

admin.site.site_header = "Property Listings Admin"
admin.site.site_title = "Listings Admin"
admin.site.index_title = "Welcome to Property Listings Administration"