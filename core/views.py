from django.contrib import messages
from django.shortcuts import render, redirect

from therapists.models import TherapistProfile
from .models import Service
from .forms import ContactForm


def home(request):
    featured_therapists = TherapistProfile.objects.filter(is_accepting_clients=True)[:3]
    services = Service.objects.all()[:4]
    return render(request, 'core/home.html', {'featured_therapists': featured_therapists, 'services': services})


def about(request):
    return render(request, 'core/about.html')


def services(request):
    return render(request, 'core/services.html', {'services': Service.objects.all()})


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks for reaching out — we'll be in touch within one business day.")
            return redirect('core:contact')
    else:
        form = ContactForm()
    return render(request, 'core/contact.html', {'form': form})
