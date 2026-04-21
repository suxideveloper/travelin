from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import AgencyProfile
from tours.models import TourPackage, Booking
from tours.forms import TourPackageForm


def agency_required(view_func):
    """Decorator: user must be logged in with agency role."""
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_agency:
            return HttpResponseForbidden('Agency access required.')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


def index(request):
    """Public list of all verified agencies."""
    agencies = AgencyProfile.objects.filter(is_verified=True)
    return render(request, 'agency/index.html', {'agencies': agencies})


def agency_detail(request, slug):
    """Public agency profile page showing their tours."""
    agency = get_object_or_404(AgencyProfile, slug=slug, is_verified=True)
    tours = agency.tours.filter(is_active=True)
    return render(request, 'agency/detail.html', {
        'agency': agency, 'tours': tours,
    })


@agency_required
def dashboard(request):
    """Agency dashboard with stats."""
    agency = request.user.agency_profile
    tours = agency.tours.all()
    bookings = Booking.objects.filter(tour__agency=agency).order_by('-created_at')
    stats = {
        'total_tours': tours.count(),
        'active_tours': tours.filter(is_active=True).count(),
        'total_bookings': bookings.count(),
        'pending_bookings': bookings.filter(status='pending').count(),
        'confirmed_bookings': bookings.filter(status='confirmed').count(),
    }
    return render(request, 'agency/dashboard.html', {
        'agency': agency,
        'tours': tours[:5],
        'bookings': bookings[:10],
        'stats': stats,
    })


@agency_required
def add_tour(request):
    """Agency creates a new tour package."""
    agency = request.user.agency_profile
    if request.method == 'POST':
        form = TourPackageForm(request.POST, request.FILES)
        if form.is_valid():
            tour = form.save(commit=False)
            tour.agency = agency
            tour.save()
            messages.success(request, 'Tour package created!')
            return redirect('agency:dashboard')
    else:
        form = TourPackageForm()
    return render(request, 'agency/tour_form.html', {
        'form': form, 'title': 'Add New Tour',
    })


@agency_required
def edit_tour(request, pk):
    """Agency edits one of their tours."""
    tour = get_object_or_404(TourPackage, pk=pk, agency=request.user.agency_profile)
    if request.method == 'POST':
        form = TourPackageForm(request.POST, request.FILES, instance=tour)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tour updated!')
            return redirect('agency:dashboard')
    else:
        form = TourPackageForm(instance=tour)
    return render(request, 'agency/tour_form.html', {
        'form': form, 'title': 'Edit Tour',
    })


@agency_required
def delete_tour(request, pk):
    """Agency deletes one of their tours."""
    tour = get_object_or_404(TourPackage, pk=pk, agency=request.user.agency_profile)
    if request.method == 'POST':
        tour.delete()
        messages.success(request, 'Tour deleted.')
        return redirect('agency:dashboard')
    return render(request, 'agency/confirm_delete.html', {'tour': tour})


@agency_required
def manage_bookings(request):
    """Agency views bookings for their tours."""
    agency = request.user.agency_profile
    bookings = Booking.objects.filter(
        tour__agency=agency
    ).select_related('user', 'tour').order_by('-created_at')
    return render(request, 'agency/bookings.html', {'bookings': bookings})


@agency_required
def update_booking_status(request, pk, status):
    """Agency confirms or cancels a booking."""
    booking = get_object_or_404(
        Booking, pk=pk, tour__agency=request.user.agency_profile,
    )
    if status in ('confirmed', 'cancelled'):
        booking.status = status
        booking.save()
        messages.success(request, f'Booking #{booking.pk} {status}.')
    return redirect('agency:bookings')
