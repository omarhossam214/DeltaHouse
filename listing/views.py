from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Listing, Room, HousePlan

import requests
from django.http import JsonResponse
import json 


def reverse_geocode(request):
    lat = request.GET.get("lat")
    lng = request.GET.get("lng")

    if not lat or not lng:
        return JsonResponse({"error": "Missing lat/lng"}, status=400)

    url = "https://nominatim.openstreetmap.org/reverse"

    params = {
        "lat": lat,
        "lon": lng,
        "format": "jsonv2",
        "addressdetails": 1,
        "zoom": 18,
        "email": "omar.hossam2147@gmail.com",
        "accept-language": "en"
    }

    headers = {
        "User-Agent": "YourAppName/1.0 (omar.hossam2147@gmail.comm)"
    }

    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        return JsonResponse(r.json())
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


def _safe_int(value, default=None):
    """
    Safely convert a POST value to int.
    Returns default (None by default) if invalid or empty.
    """
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _save_rooms(request, listing):
    """
    Handles dynamic rooms submitted in the form:
    room_title[0], room_details[0], room_amenities_0[], room_images_0[]
    room_title[1], ...
    """
    index = 0
    while True:
        room_title = request.POST.get(f'room_title[{index}]', '').strip()
        room_details = request.POST.get(f'room_details[{index}]', '').strip()
        room_amenities = request.POST.getlist(f'room_amenities_{index}[]')
        room_images = request.FILES.getlist(f'room_images_{index}[]')

        # Debug print for each room
        print(f"\n=== ROOM DATA [{index}] ===")
        print(f"room_title[{index}]: {room_title}")
        print(f"room_details[{index}]: {room_details}")
        print(f"room_amenities_{index}[]: {room_amenities}")
        print(f"room_images_{index}[] count: {len(room_images)}")
        for i, img in enumerate(room_images):
            print(f"  Image {i}: {img.name} ({img.size} bytes)")

        # Stop if no data
        if not any([room_title, room_details, room_images]):
            print(f"No more room data at index {index}, stopping.")
            break

        if room_title:
            room = Room.objects.create(
                listing=listing,
                title=room_title or None,
                details=room_details or None,
                amenities=room_amenities or None
            )

            # Save images
            for img in room_images:
                from .models import RoomImage
                RoomImage.objects.create(room=room, image=img)

        index += 1


def _save_house_plans(request, listing):
    """
    Handles dynamic house plans submitted in the form:
    plan_title[0], plan_optional[0], plan_details[0], plan_images_0[]
    """
    index = 0
    while True:
        plan_title = request.POST.get(f'plan_title[{index}]', '').strip()
        plan_optional = request.POST.get(f'plan_optional[{index}]', '').strip()
        plan_details = request.POST.get(f'plan_details[{index}]', '').strip()
        plan_images = request.FILES.getlist(f'plan_images_{index}[]')

        # Debug print for each house plan
        print(f"\n=== HOUSE PLAN DATA [{index}] ===")
        print(f"plan_title[{index}]: {plan_title}")
        print(f"plan_optional[{index}]: {plan_optional}")
        print(f"plan_details[{index}]: {plan_details}")
        print(f"plan_images_{index}[] count: {len(plan_images)}")
        for i, img in enumerate(plan_images):
            print(f"  Plan Image {i}: {img.name} ({img.size} bytes)")

        # Stop if no data
        if not any([plan_title, plan_optional, plan_details, plan_images]):
            print(f"No more house plan data at index {index}, stopping.")
            break

        if plan_title:
            from .models import HousePlan, HousePlanImage
            house_plan = HousePlan.objects.create(
                listing=listing,
                title=plan_title or None,
                optional_info=plan_optional or None,
                details=plan_details or None
            )

            for img in plan_images:
                HousePlanImage.objects.create(house_plan=house_plan, image=img)

        index += 1


@login_required
def create_listing(request):
    if request.method == 'POST':
        print("RAW POST:", request.POST)
        try:
            print("\n" + "="*50)
            print("DEBUG: FORM SUBMISSION RECEIVED")
            print("="*50)
            
            # =======================
            # BASIC DEBUG INFO
            # =======================
            print(f"\n=== REQUEST META ===")
            print(f"Content-Type: {request.META.get('CONTENT_TYPE')}")
            print(f"Method: {request.method}")
            
            print(f"\n=== FILES DATA ===")
            print(f"Total files received: {len(request.FILES)}")
            for key, files in request.FILES.lists():
                print(f"{key}: {len(files)} file(s)")
                for i, f in enumerate(files):
                    print(f"  [{i}] {f.name} - {f.size} bytes")
            
            print(f"\n=== POST DATA KEYS ===")
            all_post_keys = list(request.POST.keys())
            print(f"Total POST keys: {len(all_post_keys)}")
            print(f"POST keys: {all_post_keys[:20]}...")  # Show first 20 keys
            
            # =======================
            # BASIC LISTING INFO
            # =======================
            listing_title = request.POST.get('listing_title', '').strip()
            listing_type  = request.POST.get('listing_type', '').lower()
            price_str     = request.POST.get('price', '')
            category      = request.POST.get('category', '').lower()
            keywords      = request.POST.get('keywords', '').strip()

            print(f"\n=== BASIC LISTING INFO ===")
            print(f"listing_title: '{listing_title}'")
            print(f"listing_type: '{listing_type}'")
            print(f"price: '{price_str}'")
            print(f"category: '{category}'")
            print(f"keywords: '{keywords}'")

            if not all([listing_title, listing_type, price_str, category]):
                print("\nERROR: Missing required fields")
                print(f"Missing: {[k for k, v in {'title': listing_title, 'type': listing_type, 'price': price_str, 'category': category}.items() if not v]}")
                return render(request, 'dashboard-add-listing.html', {'error': 'Missing required fields'})

            try:
                price = int(price_str)
            except ValueError:
                print(f"\nERROR: Invalid price format: '{price_str}'")
                return render(request, 'dashboard-add-listing.html', {'error': 'Invalid price format'})

            # =======================
            # LOCATION & CONTACT
            # =======================
            address  = request.POST.get('address', '').strip()
            city     = request.POST.get('city', '').strip()
            
            # Use dummy data for email, phone, website (TODO: Remove this later)
            email    = request.POST.get('email', 'contact@property.com').strip() or 'contact@property.com'
            phone    = request.POST.get('phone', '+1-000-0000').strip() or '+1-000-0000'
            website  = request.POST.get('website', 'www.property.com').strip() or 'www.property.com'

            longitude = request.POST.get('longitude')
            latitude  = request.POST.get('latitude')

            print(f"\n=== LOCATION & CONTACT ===")
            print(f"address: '{address}'")
            print(f"city: '{city}'")
            print(f"email: '{email}'")
            print(f"phone: '{phone}'")
            print(f"website: '{website}'")
            print(f"longitude: '{longitude}'")
            print(f"latitude: '{latitude}'")

            longitude = float(longitude) if longitude else None
            latitude  = float(latitude) if latitude else None

            # =======================
            # PROPERTY DETAILS
            # =======================
            area          = _safe_int(request.POST.get('area'))
            accomodation = _safe_int(request.POST.get('accomodation'))
            yard_size     = _safe_int(request.POST.get('yard_size'))
            bedrooms      = _safe_int(request.POST.get('bedrooms'))
            bathrooms     = _safe_int(request.POST.get('bathrooms'))
            garage        = _safe_int(request.POST.get('garage'))

            details = request.POST.get('details', '').strip()
            Listing_amenitie = request.POST.getlist('Listing_amenitie')

            print(f"\n=== PROPERTY DETAILS ===")
            print(f"area: {area}")
            print(f"accomodation: {accomodation}")
            print(f"yard_size: {yard_size}")
            print(f"bedrooms: {bedrooms}")
            print(f"bathrooms: {bathrooms}")
            print(f"garage: {garage}")
            print(f"details length: {len(details)} chars")
            print(f"Listing_amenitie: {Listing_amenitie}")

            # =======================
            # MEDIA
            # =======================
            header_media_type = request.POST.get('header_media_type', '').lower()
            header_images = request.FILES.getlist('header_images')

            youtube_video = request.POST.get('video_youtube', '').strip()

            property_documents = request.FILES.getlist('property_documents')

            print(f"\n=== MEDIA ===")
            print(f"header_media_type: '{header_media_type}'")
            print(f"header_images count: {len(header_images)}")
            for i, img in enumerate(header_images):
                print(f"  Header Image {i}: {img.name} ({img.size} bytes)")
            print(f"youtube_video: '{youtube_video}'")
            print(f"property_documents count: {len(property_documents)}")
            for i, doc in enumerate(property_documents):
                print(f"  Document {i}: {doc.name} ({doc.size} bytes)")

            # =======================
            # CREATE LISTING
            # =======================
            print(f"\n=== CREATING LISTING OBJECT ===")
            
            listing = Listing.objects.create(
                listing_title=listing_title,
                listing_type=listing_type,
                listing_price=price,
                listing_category=category,
                keywords=keywords,
                address=address,
                longitude=longitude,
                latitude=latitude,
                city=city,
                email_address=email,
                phone=phone,
                website=website,
                header_media=header_media_type,
                area=area,
                accomodation=accomodation,
                yard_size=yard_size,
                bedrooms=bedrooms,
                bathrooms=bathrooms,
                garage=garage,
                details=details,
                youtubeVideo=youtube_video,
                user=request.user
            )
            
            print(f"Listing created with ID: {listing.id}")

            # ✅ Many-to-many amenities
            if Listing_amenitie:
                listing.amenities = Listing_amenitie
                listing.save()
                print(f"Amenities saved: {Listing_amenitie}")
            # =======================
            # SAVE ROOMS
            # =======================
            print(f"\n=== PROCESSING ROOMS ===")
            _save_rooms(request, listing)

            # =======================
            # SAVE HOUSE PLANS
            # =======================
            print(f"\n=== PROCESSING HOUSE PLANS ===")
            _save_house_plans(request, listing)

            # =======================
            # PROPERTY DOCUMENTS
            # =======================
            print(f"\n=== PROCESSING DOCUMENTS ===")
            for doc in property_documents:
                # TODO: implement PropertyDocument model
                print(f"  Document: {doc.name} (not saved - model not implemented)")

            print(f"\n=== PROCESSING COMPLETE ===")
            print(f"Listing ID {listing.id} created successfully!")
            print("="*50)

            return redirect('home')

        except Exception as e:
            print(f"\n!!! EXCEPTION OCCURRED !!!")
            print(f"Error type: {type(e).__name__}")
            print(f"Error message: {str(e)}")
            import traceback
            print(f"Traceback:\n{traceback.format_exc()}")
            
            return render(
                request,
                'dashboard-add-listing.html',
                {'error': f'Error creating listing: {str(e)}'}
            )

    # GET request handling
    print(f"\n=== GET REQUEST ===")
    print(f"User: {request.user}")
    return render(request, 'dashboard-add-listing.html')