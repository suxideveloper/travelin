from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db.models import Sum, Count

from accounts.models import User
from agency.models import AgencyProfile
from tours.models import TourPackage, Booking, Destination


def admin_required(view_func):
    """Decorator: user must be logged in with admin role."""
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin_user:
            return HttpResponseForbidden('Admin access required.')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@admin_required
def dashboard(request):
    """Management dashboard with platform stats."""
    stats = {
        'total_users': User.objects.filter(role='user').count(),
        'total_agencies': AgencyProfile.objects.count(),
        'verified_agencies': AgencyProfile.objects.filter(is_verified=True).count(),
        'pending_agencies': AgencyProfile.objects.filter(is_verified=False).count(),
        'total_tours': TourPackage.objects.count(),
        'active_tours': TourPackage.objects.filter(is_active=True).count(),
        'total_bookings': Booking.objects.count(),
        'total_revenue': Booking.objects.filter(
            status='confirmed'
        ).aggregate(Sum('total_price'))['total_price__sum'] or 0,
        'total_destinations': Destination.objects.count(),
    }
    recent_bookings = Booking.objects.select_related(
        'user', 'tour'
    ).order_by('-created_at')[:10]
    recent_agencies = AgencyProfile.objects.order_by('-created_at')[:5]

    return render(request, 'management/dashboard.html', {
        'stats': stats,
        'recent_bookings': recent_bookings,
        'recent_agencies': recent_agencies,
    })


@admin_required
def manage_agencies(request):
    """View and manage all agencies."""
    agencies = AgencyProfile.objects.select_related('user').all()
    return render(request, 'management/agencies.html', {'agencies': agencies})


@admin_required
def verify_agency(request, pk):
    """Toggle agency verification status."""
    agency = get_object_or_404(AgencyProfile, pk=pk)
    agency.is_verified = not agency.is_verified
    agency.save()
    status = 'verified' if agency.is_verified else 'unverified'
    messages.success(request, f'{agency.name} has been {status}.')
    return redirect('management:agencies')


@admin_required
def manage_tours(request):
    """View and moderate all tours."""
    tours = TourPackage.objects.select_related('agency', 'destination').all()
    return render(request, 'management/tours.html', {'tours': tours})


@admin_required
def toggle_tour(request, pk):
    """Toggle tour active status."""
    tour = get_object_or_404(TourPackage, pk=pk)
    tour.is_active = not tour.is_active
    tour.save()
    status = 'activated' if tour.is_active else 'deactivated'
    messages.success(request, f'Tour "{tour.title}" {status}.')
    return redirect('management:tours')


@admin_required
def manage_users(request):
    """View all platform users."""
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'management/users.html', {'users': users})
