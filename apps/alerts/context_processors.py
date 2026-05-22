from .models import Alert, UserAlertRead


def unread_alerts_count(request):
    """Inject unread alert count into every template context."""
    if request.user.is_authenticated:
        active_alerts = Alert.objects.filter(is_active=True)
        read_ids = UserAlertRead.objects.filter(
            user=request.user
        ).values_list('alert_id', flat=True)
        unread_count = active_alerts.exclude(id__in=read_ids).count()
        return {'unread_alerts_count': unread_count}
    return {'unread_alerts_count': 0}
