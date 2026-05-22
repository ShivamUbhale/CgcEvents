from django.shortcuts import render, get_object_or_404
from django.views import View
from django.views.generic import ListView, DetailView
from django.utils import timezone

from .models import Event
from apps.alerts.models import Alert
from apps.gallery.models import GalleryImage


class HomeView(View):
    """Landing page — showcases platform features and upcoming events."""
    template_name = 'home.html'

    def get(self, request):
        upcoming_events = Event.objects.filter(
            status='upcoming'
        ).order_by('date')[:6]

        live_events = Event.objects.filter(status='live').order_by('date')[:3]

        recent_alerts = Alert.objects.filter(
            is_active=True
        ).order_by('-created_at')[:3]

        featured_gallery = GalleryImage.objects.filter(
            is_featured=True
        ).order_by('-created_at')[:6]

        total_events = Event.objects.count()
        total_live = Event.objects.filter(status='live').count()

        context = {
            'upcoming_events': upcoming_events,
            'live_events': live_events,
            'recent_alerts': recent_alerts,
            'featured_gallery': featured_gallery,
            'total_events': total_events,
            'total_live': total_live,
        }
        return render(request, self.template_name, context)


class EventListView(View):
    """Public event listing page with filters."""
    template_name = 'events/event_list.html'

    def get(self, request):
        events = Event.objects.all()

        # Filters
        status_filter = request.GET.get('status', '')
        type_filter = request.GET.get('type', '')
        search_query = request.GET.get('q', '')

        if status_filter:
            events = events.filter(status=status_filter)
        if type_filter:
            events = events.filter(event_type=type_filter)
        if search_query:
            events = events.filter(name__icontains=search_query)

        context = {
            'events': events,
            'status_filter': status_filter,
            'type_filter': type_filter,
            'search_query': search_query,
            'event_types': Event.EVENT_TYPE_CHOICES,
            'upcoming_count': Event.objects.filter(status='upcoming').count(),
            'live_count': Event.objects.filter(status='live').count(),
            'completed_count': Event.objects.filter(status='completed').count(),
        }
        return render(request, self.template_name, context)


class EventDetailView(View):
    """Detailed view of a single event."""
    template_name = 'events/event_detail.html'

    def get(self, request, slug):
        event = get_object_or_404(Event, slug=slug)
        schedules = event.schedules.all()
        gallery_images = event.gallery_images.all()

        is_registered = False
        if request.user.is_authenticated:
            is_registered = event.registrations.filter(student=request.user).exists()

        context = {
            'event': event,
            'schedules': schedules,
            'gallery_images': gallery_images,
            'is_registered': is_registered,
        }
        return render(request, self.template_name, context)


def error_404(request, exception):
    return render(request, '404.html', status=404)


def error_500(request):
    return render(request, '500.html', status=500)
