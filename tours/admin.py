from django.contrib import admin
from .models import Destination, TourPackage, Booking, Review


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ['name', 'region', 'is_featured']
    list_filter = ['is_featured', 'region']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(TourPackage)
class TourPackageAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'agency', 'destination', 'price',
        'group_type', 'is_bestseller', 'is_active',
    ]
    list_filter = ['group_type', 'is_bestseller', 'is_active', 'season']
    search_fields = ['title', 'agency__name']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'pk', 'user', 'tour', 'status',
        'booking_date', 'num_travelers', 'total_price',
    ]
    list_filter = ['status']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'tour', 'rating', 'created_at']
    list_filter = ['rating']
