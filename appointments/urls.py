from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    # Booking flow
    path('book/<int:therapist_id>/', views.book_therapist, name='book_therapist'),
    path('book/<int:therapist_id>/slot/<int:slot_id>/', views.confirm_booking, name='confirm_booking'),
    path('<int:pk>/cancel/', views.cancel_appointment, name='cancel'),

    # Dashboards
    path('dashboard/client/', views.client_dashboard, name='client_dashboard'),
    path('dashboard/therapist/', views.therapist_dashboard, name='therapist_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),

    # Therapist availability management
    path('availability/add/', views.add_availability, name='add_availability'),
    path('availability/<int:pk>/delete/', views.delete_availability, name='delete_availability'),

    # Therapist actions on a booking
    path('<int:pk>/confirm/', views.therapist_confirm, name='therapist_confirm'),
    path('<int:pk>/complete/', views.therapist_complete, name='therapist_complete'),
]
