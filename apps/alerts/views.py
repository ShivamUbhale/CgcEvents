from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.http import JsonResponse

from .models import Alert, UserAlertRead


class AlertListView(View):
    """Displays all active alerts to authenticated users."""
    template_name = 'alerts/alert_list.html'

    def get(self, request):
        alerts = Alert.objects.filter(is_active=True)
        read_alert_ids = []

        if request.user.is_authenticated:
            read_alert_ids = list(
                UserAlertRead.objects.filter(
                    user=request.user
                ).values_list('alert_id', flat=True)
            )

        return render(request, self.template_name, {
            'alerts': alerts,
            'read_alert_ids': read_alert_ids,
        })


@login_required
def mark_alert_read(request, pk):
    """Mark a specific alert as read for the current user."""
    if request.method == 'POST':
        alert = get_object_or_404(Alert, pk=pk)
        UserAlertRead.objects.get_or_create(user=request.user, alert=alert)
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=405)


@login_required
def mark_all_read(request):
    """Mark all active alerts as read for the current user."""
    if request.method == 'POST':
        active_alerts = Alert.objects.filter(is_active=True)
        for alert in active_alerts:
            UserAlertRead.objects.get_or_create(user=request.user, alert=alert)
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=405)
