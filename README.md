# MindWell Consulting — Therapy Booking Website

A Django website for a therapy/consulting firm, built with a strong focus on
simplicity: plain Django templates + Bootstrap 5, SQLite by default, no JS
framework, no build step.

## Features
- Public marketing site: Home, About, Services, Contact (with an inquiry form)
- Therapist directory with specialty filtering and public profile pages
- **Appointment scheduling**: therapists publish open time slots; clients pick
  a slot and book; therapist confirms/completes; either side can cancel
- Role-based accounts (Client / Therapist / Admin) using a custom User model
- Client dashboard (my appointments, cancel)
- Therapist dashboard (manage availability, confirm/complete bookings)
- Admin dashboard (all appointments, open contact inquiries) + full Django Admin

## Quick start

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py shell -c "exec(open('seed_data.py').read())"   # optional demo data
python manage.py createsuperuser                                # if you skip seeding

python manage.py runserver
```

Visit http://127.0.0.1:8000/

### Demo accounts (created by seed_data.py)
| Role      | Username | Password        |
|-----------|----------|------------------|
| Admin     | admin    | admin12345       |
| Therapist | jsmith   | therapist12345   |
| Therapist | amuller  | therapist12345   |
| Therapist | rkim     | therapist12345   |

Clients sign up for themselves at `/accounts/signup/`.

## Project layout

```
mindwell_consulting/   # project settings & root urls
accounts/               # custom User model (CLIENT/THERAPIST/ADMIN), auth views
therapists/              # TherapistProfile, Specialty, Review
appointments/             # AvailabilitySlot, Appointment, ContactInquiry — the scheduler
core/                      # Home/About/Services/Contact + Service model
templates/                 # all HTML templates (Bootstrap 5 via CDN)
static/                    # local CSS
```

## Design notes
- **Simplicity over cleverness**: scheduling uses a straightforward
  "publish a slot → book a slot" model instead of a generic recurring-rule
  calendar engine, which keeps the whole flow readable in a handful of views.
- Slot double-booking is prevented with `select_for_update()` inside an atomic
  transaction at booking time.
- Deleting an `AvailabilitySlot` cascades to any linked `Appointment` (kept
  simple; in production you'd likely soft-delete instead).
- For production: switch `DEBUG=False`, set `ALLOWED_HOSTS`, move to
  Postgres, configure real email backend, and serve static/media via
  whitenoise/S3 or similar.
