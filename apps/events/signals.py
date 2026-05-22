"""
Signals for automatically updating event status based on date/time.
These can be triggered via a management command or Celery beat task.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Event


@receiver(post_save, sender=Event)
def auto_update_event_status(sender, instance, **kwargs):
    """
    Post-save hook: keeps status in sync with the current time.
    Full auto-update should be run via management command: manage.py update_event_status
    """
    pass  # Logic lives in management command to avoid circular saves
