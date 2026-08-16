from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model. A user is either a CLIENT (books sessions),
    a THERAPIST (delivers sessions), or an ADMIN (runs the firm).
    """

    class Role(models.TextChoices):
        CLIENT = 'CLIENT', 'Client'
        THERAPIST = 'THERAPIST', 'Therapist'
        ADMIN = 'ADMIN', 'Admin'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CLIENT)
    phone_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_client(self):
        return self.role == self.Role.CLIENT

    def is_therapist(self):
        return self.role == self.Role.THERAPIST

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
