from django.contrib import admin
from .models import EventRegistration


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'event', 'email', 'mobile', 'department', 'status', 'registered_at']
    list_filter = ['event', 'status', 'department']
    search_fields = ['full_name', 'email', 'mobile', 'college']
    list_editable = ['status']
    readonly_fields = ['registered_at']
    date_hierarchy = 'registered_at'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('event', 'student')
