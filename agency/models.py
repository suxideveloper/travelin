from django.db import models
from django.conf import settings
from django.utils.text import slugify


class AgencyProfile(models.Model):
    """Profile for travel agencies registered on the platform."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='agency_profile',
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='agency/logos/', blank=True, null=True)
    cover_image = models.ImageField(
        upload_to='agency/covers/', blank=True, null=True
    )
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=300, blank=True)
    website = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Agency Profile'
        verbose_name_plural = 'Agency Profiles'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def tour_count(self):
        return self.tours.count()

    @property
    def average_rating(self):
        from tours.models import Review
        reviews = Review.objects.filter(tour__agency=self)
        avg = reviews.aggregate(models.Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else 0
