from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify


class Event(models.Model):
    """Core event model with all event details."""

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('live', 'Live'),
        ('completed', 'Completed'),
    ]

    EVENT_TYPE_CHOICES = [
        ('technical', 'Technical'),
        ('cultural', 'Cultural'),
        ('sports', 'Sports'),
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('hackathon', 'Hackathon'),
        ('fest', 'Fest'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    banner_image = models.ImageField(
        upload_to='events/banners/', blank=True, null=True
    )
    date = models.DateField()
    time = models.TimeField()
    end_date = models.DateField(null=True, blank=True)
    venue = models.CharField(max_length=300)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES, default='other')
    registration_deadline = models.DateTimeField()
    organizer_name = models.CharField(max_length=150)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')
    is_registration_open = models.BooleanField(default=True)
    max_participants = models.PositiveIntegerField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='created_events'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date', 'time']
        verbose_name = 'Event'
        verbose_name_plural = 'Events'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Event.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def is_deadline_passed(self):
        return timezone.now() > self.registration_deadline

    @property
    def registration_count(self):
        return self.registrations.count()

    @property
    def spots_remaining(self):
        if self.max_participants:
            return max(0, self.max_participants - self.registration_count)
        return None

    @property
    def status_badge_class(self):
        mapping = {
            'upcoming': 'status-upcoming',
            'live': 'status-live',
            'completed': 'status-completed',
        }
        return mapping.get(self.status, 'status-upcoming')

    @property
    def type_icon(self):
        mapping = {
            'technical': 'bi-cpu',
            'cultural': 'bi-music-note',
            'sports': 'bi-trophy',
            'workshop': 'bi-tools',
            'seminar': 'bi-mic',
            'hackathon': 'bi-code-slash',
            'fest': 'bi-stars',
            'other': 'bi-calendar-event',
        }
        return mapping.get(self.event_type, 'bi-calendar-event')


class EventSchedule(models.Model):
    """Timeline schedule items for an event."""

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='schedules'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    speaker = models.CharField(max_length=150, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'start_time']
        verbose_name = 'Schedule Item'

    def __str__(self):
        return f"{self.event.name} — {self.title}"
