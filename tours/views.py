from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg

from .models import TourPackage, Destination, Review
from .forms import BookingForm, ReviewForm


def tour_list(request):
    """List all active tours with search & filter."""
    tours = TourPackage.objects.filter(is_active=True).select_related(
        'agency', 'destination'
    )
    destinations = Destination.objects.all()

    # Search
    q = request.GET.get('q', '')
    if q:
        tours = tours.filter(
            Q(title__icontains=q)
            | Q(destination__name__icontains=q)
            | Q(agency__name__icontains=q)
        )

    # Filter by destination
    dest = request.GET.get('destination', '')
    if dest:
        tours = tours.filter(destination__slug=dest)

    # Filter by group type
    group_type = request.GET.get('group_type', '')
    if group_type:
        tours = tours.filter(group_type=group_type)

    # Filter by price range
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    if price_min:
        tours = tours.filter(price__gte=price_min)
    if price_max:
        tours = tours.filter(price__lte=price_max)

    # Filter by duration
    duration = request.GET.get('duration', '')
    if duration:
        try:
            max_days = int(duration)
            tours = tours.filter(duration_days__lte=max_days)
        except ValueError:
            pass

    # Sort
    sort = request.GET.get('sort', 'popular')
    if sort == 'price_low':
        tours = tours.order_by('price')
    elif sort == 'price_high':
        tours = tours.order_by('-price')
    elif sort == 'newest':
        tours = tours.order_by('-created_at')
    elif sort == 'rating':
        tours = tours.annotate(avg_rating=Avg('reviews__rating')).order_by(
            '-avg_rating'
        )
    else:  # popular / default
        tours = tours.order_by('-is_bestseller', '-created_at')

    context = {
        'tours': tours,
        'destinations': destinations,
        'total_tours': tours.count(),
        'current_q': q,
        'current_dest': dest,
        'current_group_type': group_type,
        'current_sort': sort,
        'current_price_min': price_min,
        'current_price_max': price_max,
        'current_duration': duration,
        'group_type_choices': TourPackage.GroupType.choices,
    }
    return render(request, 'tours/tour_list.html', context)


def tour_detail(request, slug):
    """Show a single tour package with reviews."""
    tour = get_object_or_404(
        TourPackage.objects.select_related('agency', 'destination'),
        slug=slug, is_active=True,
    )
    reviews = tour.reviews.select_related('user').all()
    related_tours = TourPackage.objects.filter(
        destination=tour.destination, is_active=True
    ).exclude(pk=tour.pk)[:4]

    context = {
        'tour': tour,
        'reviews': reviews,
        'related_tours': related_tours,
    }
    return render(request, 'tours/tour_detail.html', context)


@login_required
def book_tour(request, slug):
    """Book a tour package."""
    tour = get_object_or_404(TourPackage, slug=slug, is_active=True)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.tour = tour
            booking.total_price = tour.price * booking.num_travelers
            booking.save()
            messages.success(request, 'Booking submitted! You will receive confirmation soon.')
            return render(request, 'tours/booking_success.html', {
                'booking': booking, 'tour': tour,
            })
    else:
        form = BookingForm()
    return render(request, 'tours/booking_form.html', {
        'form': form, 'tour': tour,
    })


@login_required
def add_review(request, slug):
    """Add a review to a tour."""
    tour = get_object_or_404(TourPackage, slug=slug, is_active=True)
    existing = Review.objects.filter(user=request.user, tour=tour).first()
    if existing:
        messages.warning(request, 'You have already reviewed this tour.')
        return redirect('tours:detail', slug=slug)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.tour = tour
            review.save()
            messages.success(request, 'Thank you for your review!')
            return redirect('tours:detail', slug=slug)
    else:
        form = ReviewForm()
    return render(request, 'tours/review_form.html', {
        'form': form, 'tour': tour,
    })
