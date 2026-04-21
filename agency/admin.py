from django.contrib import admin
from .models import AgencyProfile


@admin.register(AgencyProfile)
class AgencyProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'is_verified', 'phone', 'created_at']
    list_filter = ['is_verified']
    search_fields = ['name', 'user__username']
    prepopulated_fields = {'slug': ('name',)}
