from django.shortcuts import render, get_object_or_404
from .models import TherapistProfile, Specialty


def therapist_list(request):
    therapists = TherapistProfile.objects.filter(is_accepting_clients=True).select_related('user').prefetch_related('specialties')
    specialty_id = request.GET.get('specialty')
    if specialty_id:
        therapists = therapists.filter(specialties__id=specialty_id)
    specialties = Specialty.objects.all()
    return render(request, 'therapists/list.html', {
        'therapists': therapists,
        'specialties': specialties,
        'selected_specialty': int(specialty_id) if specialty_id else None,
    })


def therapist_detail(request, pk):
    therapist = get_object_or_404(TherapistProfile, pk=pk)
    reviews = therapist.reviews.all()[:10]
    return render(request, 'therapists/detail.html', {'therapist': therapist, 'reviews': reviews})
