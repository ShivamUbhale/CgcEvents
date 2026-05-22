from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Alert(models.Model):
    """Platform-wide announcement or alert created by admin."""

    ALERT_TYPE_CHOICES = [
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('success', 'Success'),
        ('danger', 'Danger'),
        ('event', 'Event Alert'),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    alert_type = models.CharField(
        max_length=20, choices=ALERT_TYPE_CHOICES, default='info'
    )
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='created_alerts'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Alert'
        verbose_name_plural = 'Alerts'

    def __str__(self):
        return self.title

    @property
    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False

    @property
    def alert_icon(self):
        mapping = {
            'info': 'bi-info-circle',
            'warning': 'bi-exclamation-triangle',
            'success': 'bi-check-circle',
            'danger': 'bi-x-circle',
            'event': 'bi-calendar-event',
        }
        return mapping.get(self.alert_type, 'bi-bell')


class UserAlertRead(models.Model):
    """Tracks which alerts a user has already read."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='read_alerts')
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='read_by')
    read_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'alert']

    class Meta:
        unique_together = ['user', 'alert']
        verbose_name = 'User Alert Read'

    def __str__(self):
        return f"{self.user.username} read '{self.alert.title}'"
