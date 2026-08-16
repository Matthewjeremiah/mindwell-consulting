from django import forms
from .models import Appointment, AvailabilitySlot


class BookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ('session_type', 'client_notes')
        widgets = {
            'client_notes': forms.Textarea(attrs={'rows': 4, 'placeholder': "What would you like to focus on? (optional)"}),
        }


class AvailabilitySlotForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ('date', 'start_time', 'end_time')
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }
