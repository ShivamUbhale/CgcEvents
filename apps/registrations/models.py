from django.db import models
from django.contrib.auth.models import User
from apps.events.models import Event


class EventRegistration(models.Model):
    """Stores a student's registration for an event."""

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('waitlisted', 'Waitlisted'),
    ]

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='registrations'
    )
    student = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='event_registrations'
    )
    # Captured at registration time (independent of profile changes)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    mobile = models.CharField(max_length=15)
    college = models.CharField(max_length=200)
    department = models.CharField(max_length=100)
    year = models.CharField(max_length=20)
    additional_info = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['event', 'student']
        ordering = ['-registered_at']
        verbose_name = 'Event Registration'
        verbose_name_plural = 'Event Registrations'

    def __str__(self):
        return f"{self.full_name} → {self.event.name}"
