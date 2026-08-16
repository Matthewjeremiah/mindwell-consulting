from django.contrib import admin
from .models import AvailabilitySlot, Appointment, ContactInquiry


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ('therapist', 'date', 'start_time', 'end_time', 'is_booked')
    list_filter = ('is_booked', 'date', 'therapist')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('client', 'therapist', 'slot', 'session_type', 'status', 'created_at')
    list_filter = ('status', 'session_type')
    search_fields = ('client__username', 'therapist__user__username')
    actions = ['mark_confirmed', 'mark_completed', 'mark_cancelled']

    def mark_confirmed(self, request, queryset):
        queryset.update(status='CONFIRMED')
    def mark_completed(self, request, queryset):
        queryset.update(status='COMPLETED')
    def mark_cancelled(self, request, queryset):
        for appt in queryset:
            appt.cancel()


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at', 'resolved')
    list_filter = ('resolved',)
