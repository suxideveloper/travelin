from django.db import models
from django.conf import settings
from django.utils.text import slugify


class Destination(models.Model):
    """A travel destination / region."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='destinations/', blank=True, null=True)
    region = models.CharField(max_length=100, blank=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class TourPackage(models.Model):
    """A tour package offered by an agency."""

    class GroupType(models.TextChoices):
        GUIDED = 'guided', 'Guided Groups'
        PRIVATE = 'private', 'Privately Guided'
        SELF_DRIVE = 'self_drive', 'Self-Drive'

    class PaceLevel(models.TextChoices):
        EASY = 'easy', 'Easy'
        MODERATE = 'moderate', 'Moderate'
        CHALLENGING = 'challenging', 'Challenging'

    class Season(models.TextChoices):
        SPRING = 'spring', 'Spring (Mar-May)'
        SUMMER = 'summer', 'Summer (Jun-Aug)'
        AUTUMN = 'autumn', 'Autumn (Sep-Nov)'
        WINTER = 'winter', 'Winter (Dec-Feb)'
        ALL_YEAR = 'all_year', 'All Year'

    agency = models.ForeignKey(
        'agency.AgencyProfile',
        on_delete=models.CASCADE,
        related_name='tours',
    )
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name='tours',
    )
    title = models.CharField(max_length=300)
    slug = models.SlugField(max_length=300, unique=True, blank=True)
    description = models.TextField()
    image = models.ImageField(upload_to='tours/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )
    duration_days = models.PositiveIntegerField()
    duration_nights = models.PositiveIntegerField()
    group_type = models.CharField(
        max_length=15,
        choices=GroupType.choices,
        default=GroupType.GUIDED,
    )
    pace_level = models.CharField(
        max_length=15,
        choices=PaceLevel.choices,
        default=PaceLevel.MODERATE,
    )
    season = models.CharField(
        max_length=10,
        choices=Season.choices,
        default=Season.ALL_YEAR,
    )
    max_group_size = models.PositiveIntegerField(default=16)
    is_bestseller = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    discount_percent = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    @property
    def average_rating(self):
        avg = self.reviews.aggregate(models.Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def has_discount(self):
        return self.discount_percent > 0

    @property
    def duration_display(self):
        return f"{self.duration_days} days / {self.duration_nights} nights"


class Booking(models.Model):
    """A booking made by a user for a tour package."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'
        COMPLETED = 'completed', 'Completed'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    tour = models.ForeignKey(
        TourPackage,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
    )
    booking_date = models.DateField()
    num_travelers = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking #{self.pk} — {self.user.username} → {self.tour.title}"


class Review(models.Model):
    """A review left by a user for a tour package."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
    )
    tour = models.ForeignKey(
        TourPackage,
        on_delete=models.CASCADE,
        related_name='reviews',
    )
    rating = models.PositiveIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)]
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'tour']

    def __str__(self):
        return f"{self.user.username} — {self.tour.title} ({self.rating}★)"
