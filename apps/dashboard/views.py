from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib import messages
from django.contrib.auth.models import User
from django.utils import timezone

from apps.events.models import Event, EventSchedule
from apps.events.forms import EventForm, EventScheduleForm
from apps.gallery.models import GalleryImage
from apps.gallery.forms import GalleryImageForm
from apps.alerts.models import Alert
from apps.alerts.forms import AlertForm
from apps.registrations.models import EventRegistration


def is_admin(user):
    return user.is_staff or user.is_superuser


# ─────────────────────────────────────────────
# STUDENT DASHBOARD
# ─────────────────────────────────────────────

@method_decorator(login_required, name='dispatch')
class StudentDashboardView(View):
    """Main dashboard for logged-in students."""
    template_name = 'dashboard/student_dashboard.html'

    def get(self, request):
        if request.user.is_staff:
            return redirect('dashboard:admin')

        my_registrations = EventRegistration.objects.filter(
            student=request.user
        ).select_related('event').order_by('-registered_at')[:5]

        upcoming_events = Event.objects.filter(status='upcoming').order_by('date')[:4]
        live_events = Event.objects.filter(status='live').order_by('date')

        recent_alerts = Alert.objects.filter(is_active=True).order_by('-created_at')[:5]

        context = {
            'my_registrations': my_registrations,
            'upcoming_events': upcoming_events,
            'live_events': live_events,
            'recent_alerts': recent_alerts,
            'total_registered': EventRegistration.objects.filter(student=request.user).count(),
            'profile': getattr(request.user, 'student_profile', None),
        }
        return render(request, self.template_name, context)


# ─────────────────────────────────────────────
# ADMIN DASHBOARD
# ─────────────────────────────────────────────

@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class AdminDashboardView(View):
    """Admin overview dashboard."""
    template_name = 'dashboard/admin_dashboard.html'

    def get(self, request):
        context = {
            'total_users': User.objects.filter(is_staff=False).count(),
            'total_events': Event.objects.count(),
            'total_registrations': EventRegistration.objects.count(),
            'upcoming_events': Event.objects.filter(status='upcoming').count(),
            'live_events': Event.objects.filter(status='live').count(),
            'completed_events': Event.objects.filter(status='completed').count(),
            'total_gallery': GalleryImage.objects.count(),
            'active_alerts': Alert.objects.filter(is_active=True).count(),
            'recent_events': Event.objects.order_by('-created_at')[:5],
            'recent_registrations': EventRegistration.objects.order_by('-registered_at')[:10],
            'recent_alerts': Alert.objects.order_by('-created_at')[:5],
        }
        return render(request, self.template_name, context)


# ─────────────────────────────────────────────
# ADMIN — EVENT MANAGEMENT
# ─────────────────────────────────────────────

@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class ManageEventsView(View):
    template_name = 'dashboard/manage_events.html'

    def get(self, request):
        events = Event.objects.all().order_by('-created_at')
        return render(request, self.template_name, {'events': events})


@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class EventCreateView(View):
    template_name = 'dashboard/event_form.html'

    def get(self, request):
        form = EventForm()
        return render(request, self.template_name, {'form': form, 'action': 'Create'})

    def post(self, request):
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            messages.success(request, f'Event "{event.name}" created successfully!')
            return redirect('dashboard:manage_events')
        return render(request, self.template_name, {'form': form, 'action': 'Create'})


@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class EventEditView(View):
    template_name = 'dashboard/event_form.html'

    def get(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        form = EventForm(instance=event)
        return render(request, self.template_name, {'form': form, 'event': event, 'action': 'Edit'})

    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f'Event "{event.name}" updated successfully!')
            return redirect('dashboard:manage_events')
        return render(request, self.template_name, {'form': form, 'event': event, 'action': 'Edit'})


@login_required
@user_passes_test(is_admin)
def event_delete(request, pk):
    if request.method == 'POST':
        event = get_object_or_404(Event, pk=pk)
        name = event.name
        event.delete()
        messages.success(request, f'Event "{name}" deleted.')
    return redirect('dashboard:manage_events')


# ─────────────────────────────────────────────
# ADMIN — REGISTRATIONS
# ─────────────────────────────────────────────

@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class ManageRegistrationsView(View):
    template_name = 'dashboard/manage_registrations.html'

    def get(self, request):
        event_slug = request.GET.get('event', '')
        registrations = EventRegistration.objects.all().select_related('event', 'student')

        if event_slug:
            registrations = registrations.filter(event__slug=event_slug)

        events = Event.objects.all()
        return render(request, self.template_name, {
            'registrations': registrations,
            'events': events,
            'event_slug': event_slug,
        })


# ─────────────────────────────────────────────
# ADMIN — GALLERY
# ─────────────────────────────────────────────

@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class ManageGalleryView(View):
    template_name = 'dashboard/manage_gallery.html'

    def get(self, request):
        form = GalleryImageForm()
        images = GalleryImage.objects.all().order_by('-created_at')
        return render(request, self.template_name, {'form': form, 'images': images})

    def post(self, request):
        form = GalleryImageForm(request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            img.uploaded_by = request.user
            img.save()
            messages.success(request, 'Image uploaded successfully!')
            return redirect('dashboard:manage_gallery')
        images = GalleryImage.objects.all().order_by('-created_at')
        return render(request, self.template_name, {'form': form, 'images': images})


@login_required
@user_passes_test(is_admin)
def gallery_delete(request, pk):
    if request.method == 'POST':
        img = get_object_or_404(GalleryImage, pk=pk)
        img.delete()
        messages.success(request, 'Image deleted.')
    return redirect('dashboard:manage_gallery')


# ─────────────────────────────────────────────
# ADMIN — ALERTS
# ─────────────────────────────────────────────

@method_decorator(login_required, name='dispatch')
@method_decorator(user_passes_test(is_admin), name='dispatch')
class ManageAlertsView(View):
    template_name = 'dashboard/manage_alerts.html'

    def get(self, request):
        form = AlertForm()
        alerts = Alert.objects.all().order_by('-created_at')
        return render(request, self.template_name, {'form': form, 'alerts': alerts})

    def post(self, request):
        form = AlertForm(request.POST)
        if form.is_valid():
            alert = form.save(commit=False)
            alert.created_by = request.user
            alert.save()
            messages.success(request, 'Alert created and published!')
            return redirect('dashboard:manage_alerts')
        alerts = Alert.objects.all().order_by('-created_at')
        return render(request, self.template_name, {'form': form, 'alerts': alerts})


@login_required
@user_passes_test(is_admin)
def alert_delete(request, pk):
    if request.method == 'POST':
        alert = get_object_or_404(Alert, pk=pk)
        alert.delete()
        messages.success(request, 'Alert deleted.')
    return redirect('dashboard:manage_alerts')


# Unified entry point — redirects based on role
@login_required
def dashboard_index(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('dashboard:admin')
    return redirect('dashboard:student')
