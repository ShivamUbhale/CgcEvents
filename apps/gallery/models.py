from django.db import models
from django.contrib.auth.models import User
from apps.events.models import Event


class GalleryImage(models.Model):
    """Photo gallery image — can be linked to an event or standalone."""

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE,
        related_name='gallery_images', null=True, blank=True
    )
    image = models.ImageField(upload_to='gallery/%Y/%m/')
    caption = models.CharField(max_length=300, blank=True)
    uploaded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True
    )
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Gallery Image'
        verbose_name_plural = 'Gallery Images'

    def __str__(self):
        event_name = self.event.name if self.event else 'General'
        return f"Gallery — {event_name} ({self.created_at.date()})"
