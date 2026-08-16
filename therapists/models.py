from django.conf import settings
from django.db import models


class Specialty(models.Model):
    """A therapeutic focus area, e.g. Anxiety, Couples Therapy, Grief Counseling."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'Specialties'
        ordering = ['name']

    def __str__(self):
        return self.name


class TherapistProfile(models.Model):
    """
    Extends a User (role=THERAPIST) with professional details shown
    on the public site and used to filter/search therapists.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='therapist_profile'
    )
    title = models.CharField(max_length=150, help_text="e.g. Licensed Clinical Psychologist")
    bio = models.TextField()
    specialties = models.ManyToManyField(Specialty, related_name='therapists')
    years_experience = models.PositiveIntegerField(default=0)
    session_rate = models.DecimalField(max_digits=8, decimal_places=2, help_text="Rate per session")
    photo = models.ImageField(upload_to='therapist_photos/', blank=True, null=True)
    is_accepting_clients = models.BooleanField(default=True)
    license_number = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['user__first_name']

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    def average_rating(self):
        agg = self.reviews.aggregate(models.Avg('rating'))
        return round(agg['rating__avg'], 1) if agg['rating__avg'] else None


class Review(models.Model):
    """Optional post-session feedback left by a client for a therapist."""
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name='reviews')
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.rating}/5 for {self.therapist}"
