"""
Tests for the registrations app.
Covers: EventRegistration model, registration views, cancellation.
Uses: pytest, Django TestCase, unittest, Factory Boy, Faker.
"""
import unittest
import pytest
from faker import Faker
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from apps.registrations.models import EventRegistration
from conftest import (
    EventFactory, EventRegistrationFactory, UserFactory,
    StudentProfileFactory, AdminUserFactory,
)

fake = Faker()


# ─────────────────────────────────────────────
# MODEL UNIT TESTS  (unittest — no DB)
# ─────────────────────────────────────────────

class TestEventRegistrationModel(unittest.TestCase):
    """Pure unit tests for EventRegistration string representation."""

    def test_str_contains_name_and_event(self):
        from django.contrib.auth.models import User
        from apps.events.models import Event
        import datetime

        user = User(first_name='Jane', last_name='Doe', username='jane@test.com')
        event = Event(name='Hackathon', slug='hackathon',
                      date=datetime.date.today(),
                      time=datetime.time(9, 0),
                      venue='Hall A',
                      registration_deadline=timezone.now() + timedelta(days=3),
                      organizer_name='CGC',
                      status='upcoming')
        reg = EventRegistration(
            full_name='Jane Doe',
            email='jane@test.com',
            mobile='9876543210',
            college='CGC',
            department='CSE',
            year='2nd Year',
            event=event,
            student=user,
        )
        self.assertIn('Jane Doe', str(reg))
        self.assertIn('Hackathon', str(reg))


# ─────────────────────────────────────────────
# MODEL DB TESTS  (Django TestCase)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestEventRegistrationConstraints(TestCase):
    """Test unique_together and DB-level constraints."""

    def test_cannot_register_twice_for_same_event(self):
        from django.db import IntegrityError
        reg = EventRegistrationFactory()
        with self.assertRaises(IntegrityError):
            EventRegistrationFactory(event=reg.event, student=reg.student)

    def test_can_register_for_different_events(self):
        user = UserFactory()
        ev1 = EventFactory()
        ev2 = EventFactory()
        r1 = EventRegistrationFactory(event=ev1, student=user)
        r2 = EventRegistrationFactory(event=ev2, student=user)
        self.assertNotEqual(r1.pk, r2.pk)


# ─────────────────────────────────────────────
# VIEW TESTS  (pytest-django)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestRegisterForEventView:
    """Tests for the event registration form view."""

    def test_anonymous_user_is_redirected_to_login(self, client, event):
        url = reverse('registrations:register', kwargs={'slug': event.slug})
        response = client.get(url)
        assert response.status_code == 302
        assert '/login' in response['Location']

    def test_authenticated_user_sees_registration_form(self, client_logged_in, event):
        url = reverse('registrations:register', kwargs={'slug': event.slug})
        response = client_logged_in.get(url)
        assert response.status_code == 200

    def test_already_registered_redirects(self, client, student_user, event):
        EventRegistrationFactory(event=event, student=student_user)
        client.force_login(student_user)
        url = reverse('registrations:register', kwargs={'slug': event.slug})
        response = client.get(url)
        assert response.status_code == 302

    def test_successful_registration_creates_record(self, client, student_user, event):
        client.force_login(student_user)
        url = reverse('registrations:register', kwargs={'slug': event.slug})
        data = {
            'full_name': 'Test Student',
            'email': student_user.email,
            'mobile': '9876543210',
            'college': 'CGC',
            'department': 'CSE',
            'year': '2nd Year',
            'additional_info': '',
        }
        response = client.post(url, data)
        assert response.status_code == 302
        assert EventRegistration.objects.filter(
            event=event, student=student_user
        ).exists()

    def test_registration_closed_event_redirects(self, client, student_user, db):
        closed_event = EventFactory(is_registration_open=False)
        client.force_login(student_user)
        url = reverse('registrations:register', kwargs={'slug': closed_event.slug})
        response = client.get(url)
        assert response.status_code == 302

    def test_deadline_passed_event_redirects(self, client, student_user, past_deadline_event):
        client.force_login(student_user)
        url = reverse('registrations:register', kwargs={'slug': past_deadline_event.slug})
        response = client.get(url)
        assert response.status_code == 302

    def test_invalid_form_data_rerenders(self, client, student_user, event):
        client.force_login(student_user)
        url = reverse('registrations:register', kwargs={'slug': event.slug})
        response = client.post(url, {
            'full_name': '',
            'email': 'bad',
            'mobile': 'abc',
            'college': '',
            'department': '',
            'year': '',
        })
        assert response.status_code == 200  # form re-rendered with errors


@pytest.mark.django_db
class TestMyRegistrationsView:
    """Tests for the my-registrations listing view."""

    def test_anonymous_user_is_redirected(self, client):
        response = client.get(reverse('registrations:my_registrations'))
        assert response.status_code == 302

    def test_student_sees_own_registrations(self, client, student_user):
        event = EventFactory()
        EventRegistrationFactory(event=event, student=student_user)
        client.force_login(student_user)
        response = client.get(reverse('registrations:my_registrations'))
        assert response.status_code == 200
        assert response.context['registrations'].count() == 1

    def test_student_does_not_see_others_registrations(self, client, student_user):
        other_user = UserFactory()
        event = EventFactory()
        EventRegistrationFactory(event=event, student=other_user)
        client.force_login(student_user)
        response = client.get(reverse('registrations:my_registrations'))
        assert response.context['registrations'].count() == 0


@pytest.mark.django_db
class TestCancelRegistrationView:
    """Tests for registration cancellation."""

    def test_student_can_cancel_own_registration(self, client, student_user):
        reg = EventRegistrationFactory(student=student_user)
        client.force_login(student_user)
        response = client.post(
            reverse('registrations:cancel', kwargs={'pk': reg.pk})
        )
        assert response.status_code == 302
        reg.refresh_from_db()
        assert reg.status == 'cancelled'

    def test_student_cannot_cancel_others_registration(self, client, student_user):
        other_user = UserFactory()
        reg = EventRegistrationFactory(student=other_user)
        client.force_login(student_user)
        response = client.post(
            reverse('registrations:cancel', kwargs={'pk': reg.pk})
        )
        assert response.status_code == 404

    def test_anonymous_cancel_is_redirected(self, client):
        reg = EventRegistrationFactory()
        response = client.post(
            reverse('registrations:cancel', kwargs={'pk': reg.pk})
        )
        assert response.status_code == 302
