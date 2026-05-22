from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.events.models import Event


class Command(BaseCommand):
    help = 'Auto-update event statuses based on current date/time.'

    def handle(self, *args, **kwargs):
        now = timezone.now()
        today = now.date()

        # Mark events as live if date is today and time has passed
        live_updated = Event.objects.filter(
            status='upcoming', date=today
        ).update(status='live')

        # Mark events as completed if date has passed
        completed_updated = Event.objects.filter(
            status__in=['upcoming', 'live'], date__lt=today
        ).update(status='completed')

        self.stdout.write(
            self.style.SUCCESS(
                f'Updated: {live_updated} events → Live, {completed_updated} events → Completed'
            )
        )
