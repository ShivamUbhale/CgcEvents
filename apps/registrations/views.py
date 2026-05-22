from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib import messages
from django.utils import timezone

from apps.events.models import Event
from .models import EventRegistration
from .forms import EventRegistrationForm


@method_decorator(login_required, name='dispatch')
class RegisterForEventView(View):
    """Handles student registration for a specific event."""
    template_name = 'registrations/register_form.html'

    def get(self, request, slug):
        event = get_object_or_404(Event, slug=slug)

        # Redirect if already registered
        if EventRegistration.objects.filter(event=event, student=request.user).exists():
            messages.info(request, 'You are already registered for this event.')
            return redirect('events:detail', slug=slug)

        # Check if registration is open
        if not event.is_registration_open or event.is_deadline_passed:
            messages.warning(request, 'Registration for this event is closed.')
            return redirect('events:detail', slug=slug)

        # Pre-fill form with profile data
        profile = getattr(request.user, 'student_profile', None)
        initial = {
            'full_name': request.user.get_full_name(),
            'email': request.user.email,
            'mobile': profile.mobile if profile else '',
            'college': profile.college_name if profile else '',
            'department': profile.department if profile else '',
            'year': profile.get_year_display() if profile else '',
        }
        form = EventRegistrationForm(initial=initial)
        return render(request, self.template_name, {'form': form, 'event': event})

    def post(self, request, slug):
        event = get_object_or_404(Event, slug=slug)

        if EventRegistration.objects.filter(event=event, student=request.user).exists():
            messages.info(request, 'You are already registered for this event.')
            return redirect('events:detail', slug=slug)

        if not event.is_registration_open or event.is_deadline_passed:
            messages.warning(request, 'Registration for this event is closed.')
            return redirect('events:detail', slug=slug)

        form = EventRegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.event = event
            registration.student = request.user
            registration.save()
            messages.success(
                request,
                f'Successfully registered for {event.name}! See you there.'
            )
            return redirect('registrations:my_registrations')

        return render(request, self.template_name, {'form': form, 'event': event})


@method_decorator(login_required, name='dispatch')
class MyRegistrationsView(View):
    """Displays all events a student has registered for."""
    template_name = 'registrations/my_registrations.html'

    def get(self, request):
        registrations = EventRegistration.objects.filter(
            student=request.user
        ).select_related('event').order_by('-registered_at')

        return render(request, self.template_name, {
            'registrations': registrations,
            'now': timezone.now(),
        })


@login_required
def cancel_registration(request, pk):
    """Cancel a registration (student can cancel their own)."""
    registration = get_object_or_404(EventRegistration, pk=pk, student=request.user)
    if request.method == 'POST':
        event_name = registration.event.name
        registration.status = 'cancelled'
        registration.save()
        messages.success(request, f'Registration for {event_name} has been cancelled.')
    return redirect('registrations:my_registrations')
