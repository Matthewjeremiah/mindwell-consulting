from django.db import models


class Service(models.Model):
    """A service offering shown on the Services page, e.g. Individual Therapy, Couples Counseling."""
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=255)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True, help_text="Bootstrap icon class, e.g. bi-heart")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name
