"""
Tests for the dashboard app.
Covers: student dashboard, admin dashboard, event CRUD, gallery/alert management.
Uses: pytest, Django TestCase, Factory Boy, Faker.
"""
import pytest
from faker import Faker
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta, date

from apps.events.models import Event
from apps.alerts.models import Alert
from apps.gallery.models import GalleryImage
from conftest import (
    EventFactory, EventRegistrationFactory, AlertFactory,
    GalleryImageFactory, UserFactory, AdminUserFactory, StudentProfileFactory,
)

fake = Faker()


# ─────────────────────────────────────────────
# STUDENT DASHBOARD
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestStudentDashboard:
    """Tests for the student-facing dashboard."""

    def test_anonymous_user_is_redirected(self, client):
        response = client.get(reverse('dashboard:student'))
        assert response.status_code == 302

    def test_student_sees_dashboard(self, client, student_user):
        client.force_login(student_user)
        response = client.get(reverse('dashboard:student'))
        assert response.status_code == 200

    def test_admin_is_redirected_to_admin_dashboard(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:student'))
        assert response.status_code == 302

    def test_dashboard_index_routes_student_correctly(self, client, student_user):
        client.force_login(student_user)
        response = client.get(reverse('dashboard:index'))
        assert response.status_code == 302
        assert 'student' in response['Location']

    def test_dashboard_index_routes_admin_correctly(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:index'))
        assert response.status_code == 302
        assert 'admin' in response['Location']

    def test_student_registrations_shown_in_context(self, client, student_user):
        event = EventFactory()
        EventRegistrationFactory(event=event, student=student_user)
        client.force_login(student_user)
        response = client.get(reverse('dashboard:student'))
        assert response.context['total_registered'] == 1


# ─────────────────────────────────────────────
# ADMIN DASHBOARD
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestAdminDashboard:
    """Tests for the admin dashboard overview."""

    def test_student_cannot_access_admin_dashboard(self, client, student_user):
        client.force_login(student_user)
        response = client.get(reverse('dashboard:admin'))
        assert response.status_code in (302, 403)

    def test_admin_sees_dashboard(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:admin'))
        assert response.status_code == 200

    def test_admin_dashboard_context_stats(self, client, admin_user, db):
        EventFactory.create_batch(2, status='upcoming')
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:admin'))
        assert response.context['upcoming_events'] >= 2


# ─────────────────────────────────────────────
# ADMIN — EVENT MANAGEMENT
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestAdminEventManagement:
    """Tests for admin event CRUD via dashboard."""

    def _event_post_data(self, **overrides):
        data = {
            'name': fake.unique.catch_phrase(),
            'description': fake.paragraph(),
            'date': (date.today() + timedelta(days=10)).isoformat(),
            'time': '10:00',
            'venue': fake.address(),
            'event_type': 'technical',
            'registration_deadline': (
                timezone.now() + timedelta(days=7)
            ).strftime('%Y-%m-%dT%H:%M'),
            'organizer_name': fake.name(),
            'status': 'upcoming',
            'is_registration_open': True,
        }
        data.update(overrides)
        return data

    def test_manage_events_page_loads(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:manage_events'))
        assert response.status_code == 200

    def test_student_cannot_access_manage_events(self, client, student_user):
        client.force_login(student_user)
        response = client.get(reverse('dashboard:manage_events'))
        assert response.status_code in (302, 403)

    def test_admin_can_create_event(self, client, admin_user):
        client.force_login(admin_user)
        data = self._event_post_data()
        response = client.post(reverse('dashboard:event_create'), data)
        assert response.status_code == 302
        assert Event.objects.filter(name=data['name']).exists()

    def test_admin_can_edit_event(self, client, admin_user, event):
        client.force_login(admin_user)
        data = self._event_post_data(name='Updated Event Name')
        response = client.post(
            reverse('dashboard:event_edit', kwargs={'pk': event.pk}), data
        )
        assert response.status_code == 302
        event.refresh_from_db()
        assert event.name == 'Updated Event Name'

    def test_admin_can_delete_event(self, client, admin_user, event):
        pk = event.pk
        client.force_login(admin_user)
        response = client.post(
            reverse('dashboard:event_delete', kwargs={'pk': pk})
        )
        assert response.status_code == 302
        assert not Event.objects.filter(pk=pk).exists()

    def test_edit_nonexistent_event_returns_404(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(
            reverse('dashboard:event_edit', kwargs={'pk': 99999})
        )
        assert response.status_code == 404


# ─────────────────────────────────────────────
# ADMIN — ALERT MANAGEMENT
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestAdminAlertManagement:
    """Tests for alert creation and deletion via dashboard."""

    def test_manage_alerts_page_loads(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:manage_alerts'))
        assert response.status_code == 200

    def test_admin_can_create_alert(self, client, admin_user):
        client.force_login(admin_user)
        response = client.post(reverse('dashboard:manage_alerts'), {
            'title': 'New Alert',
            'message': 'This is a test alert.',
            'alert_type': 'info',
            'is_active': True,
        })
        assert response.status_code == 302
        assert Alert.objects.filter(title='New Alert').exists()

    def test_admin_can_delete_alert(self, client, admin_user, alert):
        pk = alert.pk
        client.force_login(admin_user)
        response = client.post(
            reverse('dashboard:alert_delete', kwargs={'pk': pk})
        )
        assert response.status_code == 302
        assert not Alert.objects.filter(pk=pk).exists()


# ─────────────────────────────────────────────
# ADMIN — GALLERY MANAGEMENT
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestAdminGalleryManagement:
    """Tests for gallery management via dashboard."""

    def test_manage_gallery_page_loads(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:manage_gallery'))
        assert response.status_code == 200

    def test_admin_can_delete_gallery_image(self, client, admin_user, db):
        img = GalleryImageFactory()
        pk = img.pk
        client.force_login(admin_user)
        response = client.post(
            reverse('dashboard:gallery_delete', kwargs={'pk': pk})
        )
        assert response.status_code == 302
        assert not GalleryImage.objects.filter(pk=pk).exists()


# ─────────────────────────────────────────────
# ADMIN — REGISTRATIONS VIEW
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestAdminManageRegistrations:
    """Tests for the admin registrations list view."""

    def test_manage_registrations_returns_200(self, client, admin_user, db):
        client.force_login(admin_user)
        response = client.get(reverse('dashboard:manage_registrations'))
        assert response.status_code == 200

    def test_event_filter_works(self, client, admin_user, db):
        event1 = EventFactory()
        event2 = EventFactory()
        reg1 = EventRegistrationFactory(event=event1)
        reg2 = EventRegistrationFactory(event=event2)
        client.force_login(admin_user)
        response = client.get(
            reverse('dashboard:manage_registrations') + f'?event={event1.slug}'
        )
        registrations = list(response.context['registrations'])
        assert reg1 in registrations
        assert reg2 not in registrations
