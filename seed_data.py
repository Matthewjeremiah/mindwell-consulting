import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mindwell_consulting.settings')
django.setup()

import urllib.request
from datetime import date, timedelta, time
from django.core.files.base import ContentFile
from accounts.models import User
from therapists.models import Specialty, TherapistProfile
from appointments.models import AvailabilitySlot
from core.models import Service

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@mindwell.test', 'admin12345', role=User.Role.ADMIN)

specialties = ['Anxiety', 'Depression', 'Couples Therapy', 'Grief Counseling', 'Trauma & PTSD', 'Family Therapy']
spec_objs = [Specialty.objects.get_or_create(name=n)[0] for n in specialties]

services = [
    ('Individual Therapy', 'individual-therapy', 'One-on-one sessions tailored to you.', 'Personalized talk therapy to work through anxiety, depression, stress, and life transitions with a licensed clinician.', 'bi-person-heart'),
    ('Couples Counseling', 'couples-counseling', 'Rebuild connection and communication.', 'Structured sessions for couples navigating conflict, trust, or major life changes together.', 'bi-people'),
    ('Family Therapy', 'family-therapy', 'Support for the whole household.', 'Facilitated sessions that help families communicate, resolve conflict, and support one another.', 'bi-house-heart'),
    ('Corporate Wellness Consulting', 'corporate-wellness', 'Mental health support for teams.', 'Workshops and consulting for organizations investing in employee mental wellbeing.', 'bi-briefcase'),
]
for name, slug, short, desc, icon in services:
    Service.objects.get_or_create(slug=slug, defaults=dict(name=name, short_description=short, description=desc, icon=icon))

# username -> a free, royalty-free placeholder headshot (pravatar.cc, no auth needed)
avatar_urls = {
    'jsmith': 'https://i.pravatar.cc/500?img=13',
    'amuller': 'https://i.pravatar.cc/500?img=47',
    'rkim': 'https://i.pravatar.cc/500?img=33',
}

therapist_seed = [
    ('jsmith', 'Jordan', 'Smith', 'Licensed Clinical Psychologist', 8, 120, [0, 1, 4]),
    ('amuller', 'Amara', 'Muller', 'Licensed Marriage & Family Therapist', 12, 150, [2, 5]),
    ('rkim', 'Ryan', 'Kim', 'Licensed Clinical Social Worker', 5, 100, [1, 4, 3]),
]
for username, first, last, title, years, rate, spec_idx in therapist_seed:
    user, created = User.objects.get_or_create(username=username, defaults=dict(
        first_name=first, last_name=last, email=f'{username}@mindwell.test', role=User.Role.THERAPIST
    ))
    if created:
        user.set_password('therapist12345')
        user.save()
    profile, _ = TherapistProfile.objects.get_or_create(user=user, defaults=dict(
        title=title, bio=f"{first} is a {title.lower()} with {years} years of experience helping clients build healthier, more fulfilling lives.",
        years_experience=years, session_rate=rate,
    ))
    profile.specialties.set([spec_objs[i] for i in spec_idx])

    if not profile.photo:
        url = avatar_urls.get(username)
        if url:
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                data = urllib.request.urlopen(req, timeout=10).read()
                profile.photo.save(f'{username}.jpg', ContentFile(data), save=True)
                print(f"Downloaded photo for {username}")
            except Exception as e:
                print(f"Could not fetch photo for {username}: {e}")

    for d in range(1, 8):
        the_date = date.today() + timedelta(days=d)
        for hour in (9, 11, 14):
            AvailabilitySlot.objects.get_or_create(
                therapist=profile, date=the_date, start_time=time(hour, 0),
                defaults=dict(end_time=time(hour + 1, 0))
            )

print("Seed complete.")
