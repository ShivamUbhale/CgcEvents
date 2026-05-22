from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_index, name='index'),
    path('student/', views.StudentDashboardView.as_view(), name='student'),
    path('admin/', views.AdminDashboardView.as_view(), name='admin'),

    # Event management
    path('events/', views.ManageEventsView.as_view(), name='manage_events'),
    path('events/create/', views.EventCreateView.as_view(), name='event_create'),
    path('events/<int:pk>/edit/', views.EventEditView.as_view(), name='event_edit'),
    path('events/<int:pk>/delete/', views.event_delete, name='event_delete'),

    # Registrations
    path('registrations/', views.ManageRegistrationsView.as_view(), name='manage_registrations'),

    # Gallery
    path('gallery/', views.ManageGalleryView.as_view(), name='manage_gallery'),
    path('gallery/<int:pk>/delete/', views.gallery_delete, name='gallery_delete'),

    # Alerts
    path('alerts/', views.ManageAlertsView.as_view(), name='manage_alerts'),
    path('alerts/<int:pk>/delete/', views.alert_delete, name='alert_delete'),
]
