from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError

from therapists.models import TherapistProfile


class AvailabilitySlot(models.Model):
    """
    A single bookable block of time that a therapist has opened up.
    Created by the therapist (or an admin on their behalf).
    """
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name='availability_slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ('therapist', 'date', 'start_time')

    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError('End time must be after start time.')

    def __str__(self):
        return f"{self.therapist} — {self.date} {self.start_time.strftime('%H:%M')}"


class Appointment(models.Model):
    """
    A client's booking against one therapist AvailabilitySlot.
    This is the central object in the scheduling feature.
    """

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Confirmation'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        COMPLETED = 'COMPLETED', 'Completed'

    class SessionType(models.TextChoices):
        VIDEO = 'VIDEO', 'Video Call'
        PHONE = 'PHONE', 'Phone Call'
        IN_PERSON = 'IN_PERSON', 'In Person'

    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='appointments')
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name='appointments')
    slot = models.OneToOneField(AvailabilitySlot, on_delete=models.CASCADE, related_name='appointment')
    session_type = models.CharField(max_length=20, choices=SessionType.choices, default=SessionType.VIDEO)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    client_notes = models.TextField(blank=True, help_text="What would you like to focus on?")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-slot__date', '-slot__start_time']

    def __str__(self):
        return f"{self.client} with {self.therapist} on {self.slot.date}"

    def cancel(self):
        self.status = self.Status.CANCELLED
        self.slot.is_booked = False
        self.slot.save(update_fields=['is_booked'])
        self.save(update_fields=['status'])


class ContactInquiry(models.Model):
    """General 'contact us' inquiry from the public site (not tied to a login)."""
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = 'Contact inquiries'
        ordering = ['-created_at']

    def __str__(self):
        return f"Inquiry from {self.name} ({self.created_at:%Y-%m-%d})"
