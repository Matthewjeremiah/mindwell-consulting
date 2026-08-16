from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from therapists.models import TherapistProfile
from .forms import BookingForm, AvailabilitySlotForm
from .models import AvailabilitySlot, Appointment, ContactInquiry


def _require_role(user, role):
    if not (user.role == role or user.is_superuser):
        raise PermissionDenied


# ---------- Booking flow (client-facing) ----------

@login_required
def book_therapist(request, therapist_id):
    """Step 1: client picks an open slot for a given therapist."""
    therapist = get_object_or_404(TherapistProfile, pk=therapist_id)
    slots = AvailabilitySlot.objects.filter(
        therapist=therapist, is_booked=False, date__gte=date.today()
    ).order_by('date', 'start_time')
    return render(request, 'appointments/book_therapist.html', {'therapist': therapist, 'slots': slots})


@login_required
@transaction.atomic
def confirm_booking(request, therapist_id, slot_id):
    """Step 2: client confirms session type/notes and the appointment is created."""
    therapist = get_object_or_404(TherapistProfile, pk=therapist_id)
    slot = get_object_or_404(AvailabilitySlot.objects.select_for_update(), pk=slot_id, therapist=therapist)

    if slot.is_booked:
        messages.error(request, 'Sorry, that slot was just booked by someone else. Please pick another.')
        return redirect('appointments:book_therapist', therapist_id=therapist.id)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.client = request.user
            appointment.therapist = therapist
            appointment.slot = slot
            appointment.save()
            slot.is_booked = True
            slot.save(update_fields=['is_booked'])
            messages.success(request, 'Your session request has been sent! The therapist will confirm shortly.')
            return redirect('appointments:client_dashboard')
    else:
        form = BookingForm()
    return render(request, 'appointments/confirm_booking.html', {'therapist': therapist, 'slot': slot, 'form': form})


@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if appointment.client != request.user and appointment.therapist.user != request.user and not request.user.is_superuser:
        raise PermissionDenied
    appointment.cancel()
    messages.info(request, 'Appointment cancelled.')
    return redirect('accounts:dashboard')


# ---------- Dashboards ----------

@login_required
def client_dashboard(request):
    appointments = Appointment.objects.filter(client=request.user).select_related('therapist__user', 'slot')
    return render(request, 'appointments/client_dashboard.html', {'appointments': appointments})


@login_required
def therapist_dashboard(request):
    _require_role(request.user, 'THERAPIST')
    profile = get_object_or_404(TherapistProfile, user=request.user)
    appointments = Appointment.objects.filter(therapist=profile).select_related('client', 'slot')
    upcoming_slots = profile.availability_slots.filter(date__gte=date.today())
    return render(request, 'appointments/therapist_dashboard.html', {
        'appointments': appointments, 'profile': profile, 'upcoming_slots': upcoming_slots,
    })


@login_required
def admin_dashboard(request):
    if not (request.user.role == 'ADMIN' or request.user.is_superuser):
        raise PermissionDenied
    appointments = Appointment.objects.select_related('client', 'therapist__user', 'slot').all()[:100]
    inquiries = ContactInquiry.objects.filter(resolved=False)
    return render(request, 'appointments/admin_dashboard.html', {'appointments': appointments, 'inquiries': inquiries})


# ---------- Therapist manages availability & bookings ----------

@login_required
def add_availability(request):
    _require_role(request.user, 'THERAPIST')
    profile = get_object_or_404(TherapistProfile, user=request.user)
    if request.method == 'POST':
        form = AvailabilitySlotForm(request.POST)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.therapist = profile
            slot.full_clean()
            slot.save()
            messages.success(request, 'Availability added.')
            return redirect('appointments:therapist_dashboard')
    else:
        form = AvailabilitySlotForm()
    return render(request, 'appointments/add_availability.html', {'form': form})


@login_required
def delete_availability(request, pk):
    _require_role(request.user, 'THERAPIST')
    slot = get_object_or_404(AvailabilitySlot, pk=pk, therapist__user=request.user)
    if not slot.is_booked:
        slot.delete()
        messages.info(request, 'Slot removed.')
    return redirect('appointments:therapist_dashboard')


@login_required
def therapist_confirm(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, therapist__user=request.user)
    appointment.status = Appointment.Status.CONFIRMED
    appointment.save(update_fields=['status'])
    messages.success(request, 'Appointment confirmed.')
    return redirect('appointments:therapist_dashboard')


@login_required
def therapist_complete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, therapist__user=request.user)
    appointment.status = Appointment.Status.COMPLETED
    appointment.save(update_fields=['status'])
    messages.success(request, 'Appointment marked completed.')
    return redirect('appointments:therapist_dashboard')
