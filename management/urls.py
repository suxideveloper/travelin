from django.urls import path
from . import views

app_name = 'management'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('agencies/', views.manage_agencies, name='agencies'),
    path('agencies/<int:pk>/verify/', views.verify_agency, name='verify_agency'),
    path('tours/', views.manage_tours, name='tours'),
    path('tours/<int:pk>/toggle/', views.toggle_tour, name='toggle_tour'),
    path('users/', views.manage_users, name='users'),
]
