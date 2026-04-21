from django.urls import path
from . import views

app_name = 'agency'

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('tours/add/', views.add_tour, name='add_tour'),
    path('tours/<int:pk>/edit/', views.edit_tour, name='edit_tour'),
    path('tours/<int:pk>/delete/', views.delete_tour, name='delete_tour'),
    path('bookings/', views.manage_bookings, name='bookings'),
    path('bookings/<int:pk>/<str:status>/', views.update_booking_status, name='update_booking'),
    path('<slug:slug>/', views.agency_detail, name='detail'),
]
