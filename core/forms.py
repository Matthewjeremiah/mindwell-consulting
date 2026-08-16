from django import forms
from appointments.models import ContactInquiry


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactInquiry
        fields = ('name', 'email', 'phone_number', 'message')
        widgets = {'message': forms.Textarea(attrs={'rows': 5})}
