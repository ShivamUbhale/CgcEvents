from django import forms
from .models import Event, EventSchedule


class EventForm(forms.ModelForm):
    """Admin form for creating and editing events."""

    class Meta:
        model = Event
        fields = [
            'name', 'description', 'banner_image', 'date', 'time',
            'end_date', 'venue', 'event_type', 'registration_deadline',
            'organizer_name', 'status', 'is_registration_open',
            'max_participants', 'is_featured',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
            'registration_deadline': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class EventScheduleForm(forms.ModelForm):
    class Meta:
        model = EventSchedule
        fields = ['title', 'description', 'start_time', 'end_time', 'speaker', 'order']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }
