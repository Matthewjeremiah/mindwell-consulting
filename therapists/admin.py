from django.contrib import admin
from .models import Specialty, TherapistProfile, Review


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(TherapistProfile)
class TherapistProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'years_experience', 'session_rate', 'is_accepting_clients')
    list_filter = ('is_accepting_clients', 'specialties')
    filter_horizontal = ('specialties',)
    search_fields = ('user__first_name', 'user__last_name', 'title')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('therapist', 'client', 'rating', 'created_at')
    list_filter = ('rating',)
