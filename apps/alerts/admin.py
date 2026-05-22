from django.contrib import admin
from .models import Alert, UserAlertRead


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['title', 'alert_type', 'is_active', 'created_by', 'created_at', 'expires_at']
    list_filter = ['alert_type', 'is_active']
    list_editable = ['is_active']
    search_fields = ['title', 'message']
    readonly_fields = ['created_at']


admin.site.register(UserAlertRead)
