from django.contrib import admin
from .models import Event, EventSchedule


class EventScheduleInline(admin.TabularInline):
    model = EventSchedule
    extra = 1


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['name', 'date', 'time', 'venue', 'event_type', 'status', 'registration_count', 'is_featured']
    list_filter = ['status', 'event_type', 'is_featured', 'date']
    search_fields = ['name', 'organizer_name', 'venue']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['status', 'is_featured']
    inlines = [EventScheduleInline]
    readonly_fields = ['created_at', 'updated_at', 'registration_count']

    def registration_count(self, obj):
        return obj.registration_count
    registration_count.short_description = 'Registrations'


@admin.register(EventSchedule)
class EventScheduleAdmin(admin.ModelAdmin):
    list_display = ['event', 'title', 'start_time', 'end_time', 'speaker']
    list_filter = ['event']
