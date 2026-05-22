from django.shortcuts import render
from django.views import View
from .models import GalleryImage
from apps.events.models import Event


class GalleryView(View):
    """Public gallery — shows all photos with optional event filter."""
    template_name = 'gallery/gallery.html'

    def get(self, request):
        images = GalleryImage.objects.all()
        event_filter = request.GET.get('event', '')

        if event_filter:
            images = images.filter(event__slug=event_filter)

        events_with_gallery = Event.objects.filter(
            gallery_images__isnull=False
        ).distinct()

        context = {
            'images': images,
            'events_with_gallery': events_with_gallery,
            'event_filter': event_filter,
        }
        return render(request, self.template_name, context)
