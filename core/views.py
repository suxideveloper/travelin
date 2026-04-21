from django.shortcuts import render
from tours.models import TourPackage, Destination
from agency.models import AgencyProfile


def home(request):
    """Render the main landing page with dynamic data."""
    featured_destinations = Destination.objects.filter(is_featured=True)[:6]
    all_destinations = Destination.objects.all()
    top_tours = TourPackage.objects.filter(
        is_active=True
    ).select_related('agency', 'destination').order_by(
        '-is_bestseller', '-created_at'
    )[:6]
    featured_agencies = AgencyProfile.objects.filter(is_verified=True)[:4]

    context = {
        'featured_destinations': featured_destinations,
        'all_destinations': all_destinations,
        'top_tours': top_tours,
        'featured_agencies': featured_agencies,
    }
    return render(request, 'home.html', context)
