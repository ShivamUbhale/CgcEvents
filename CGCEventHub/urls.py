from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.events.views import HomeView

urlpatterns = [
    # Home
    path('', HomeView.as_view(), name='home'),

    # Django Admin
    path('admin/', admin.site.urls),

    # App URLs
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('events/', include('apps.events.urls', namespace='events')),
    path('gallery/', include('apps.gallery.urls', namespace='gallery')),
    path('alerts/', include('apps.alerts.urls', namespace='alerts')),
    path('registrations/', include('apps.registrations.urls', namespace='registrations')),
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'apps.events.views.error_404'
handler500 = 'apps.events.views.error_500'
