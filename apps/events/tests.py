"""
Tests for the events app.
Covers: Event model, EventSchedule model, slug generation, views (list, detail, home).
Uses: pytest, Django TestCase, unittest, Factory Boy, Faker.
"""
import unittest
import pytest
from faker import Faker
from datetime import date, timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.events.models import Event, EventSchedule
from conftest import EventFactory, EventScheduleFactory, AdminUserFactory, UserFactory

fake = Faker()


# ─────────────────────────────────────────────
# MODEL UNIT TESTS  (unittest — no DB)
# ─────────────────────────────────────────────

class TestEventModelProperties(unittest.TestCase):
    """Pure unit tests for Event model properties — no database required."""

    def _make_event(self, **kwargs):
        defaults = dict(
            name='Test Event',
            slug='test-event',
            description='desc',
            date=date.today() + timedelta(days=7),
            time=None,
            venue='Hall A',
            event_type='technical',
            registration_deadline=timezone.now() + timedelta(days=5),
            organizer_name='Organizer',
            status='upcoming',
            is_registration_open=True,
            max_participants=None,
        )
        defaults.update(kwargs)
        ev = Event.__new__(Event)
        ev.__dict__.update(defaults)
        return ev

    def test_is_deadline_passed_false_for_future(self):
        ev = self._make_event(registration_deadline=timezone.now() + timedelta(hours=1))
        self.assertFalse(ev.is_deadline_passed)

    def test_is_deadline_passed_true_for_past(self):
        ev = self._make_event(registration_deadline=timezone.now() - timedelta(hours=1))
        self.assertTrue(ev.is_deadline_passed)

    def test_spots_remaining_returns_none_when_no_limit(self):
        ev = self._make_event(max_participants=None)
        self.assertIsNone(ev.spots_remaining)

    def test_status_badge_class_mapping(self):
        for status, expected_class in [
            ('upcoming', 'status-upcoming'),
            ('live', 'status-live'),
            ('completed', 'status-completed'),
        ]:
            ev = self._make_event(status=status)
            self.assertEqual(ev.status_badge_class, expected_class)

    def test_type_icon_returns_string(self):
        ev = self._make_event(event_type='hackathon')
        self.assertIsInstance(ev.type_icon, str)
        self.assertTrue(ev.type_icon.startswith('bi-'))

    def test_str_returns_event_name(self):
        ev = self._make_event()
        ev.name = 'Hackathon 2026'
        self.assertEqual(str(ev), 'Hackathon 2026')


# ─────────────────────────────────────────────
# MODEL DB TESTS  (Django TestCase)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestEventSlugGeneration(TestCase):
    """Test automatic slug generation and uniqueness."""

    def test_slug_is_generated_on_save(self):
        event = EventFactory(name='My Unique Event Name')
        self.assertEqual(event.slug, slugify('My Unique Event Name'))

    def test_duplicate_names_get_different_slugs(self):
        ev1 = EventFactory(name='Duplicate Name')
        ev2 = EventFactory(name='Duplicate Name')
        self.assertNotEqual(ev1.slug, ev2.slug)
        self.assertTrue(ev2.slug.startswith(slugify('Duplicate Name')))

    def test_provided_slug_is_kept(self):
        event = EventFactory(name='Any Name', slug='custom-slug')
        self.assertEqual(event.slug, 'custom-slug')


@pytest.mark.django_db
class TestEventRegistrationCount(TestCase):
    """Test registration_count and spots_remaining with real DB."""

    def test_registration_count_zero_on_new_event(self):
        event = EventFactory()
        self.assertEqual(event.registration_count, 0)

    def test_spots_remaining_decreases_on_registration(self):
        from conftest import EventRegistrationFactory
        event = EventFactory(max_participants=10)
        EventRegistrationFactory(event=event)
        EventRegistrationFactory(event=event)
        self.assertEqual(event.spots_remaining, 8)

    def test_spots_remaining_never_negative(self):
        from conftest import EventRegistrationFactory
        event = EventFactory(max_participants=1)
        EventRegistrationFactory(event=event)
        EventRegistrationFactory(event=event)
        self.assertGreaterEqual(event.spots_remaining, 0)


# ─────────────────────────────────────────────
# VIEW TESTS  (pytest-django)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestHomeView:
    """Tests for the public home page."""

    def test_home_returns_200(self, client):
        response = client.get(reverse('home'))
        assert response.status_code == 200

    def test_home_context_contains_events(self, client, db):
        EventFactory(status='upcoming')
        response = client.get(reverse('home'))
        assert 'upcoming_events' in response.context

    def test_home_shows_live_events(self, client, db):
        EventFactory(status='live')
        response = client.get(reverse('home'))
        assert response.context['total_live'] >= 1


@pytest.mark.django_db
class TestEventListView:
    """Tests for the public event listing page."""

    def test_event_list_returns_200(self, client):
        response = client.get(reverse('events:list'))
        assert response.status_code == 200

    def test_event_list_shows_all_events(self, client, db):
        EventFactory.create_batch(3)
        response = client.get(reverse('events:list'))
        assert len(response.context['events']) >= 3

    def test_status_filter_works(self, client, db):
        EventFactory(status='upcoming')
        EventFactory(status='live')
        response = client.get(reverse('events:list') + '?status=live')
        events = response.context['events']
        assert all(e.status == 'live' for e in events)

    def test_type_filter_works(self, client, db):
        EventFactory(event_type='cultural')
        EventFactory(event_type='sports')
        response = client.get(reverse('events:list') + '?type=cultural')
        events = response.context['events']
        assert all(e.event_type == 'cultural' for e in events)

    def test_search_filter_works(self, client, db):
        EventFactory(name='Unique Python Workshop')
        response = client.get(reverse('events:list') + '?q=python')
        events = list(response.context['events'])
        assert len(events) >= 1

    def test_empty_results_with_no_match(self, client, db):
        response = client.get(reverse('events:list') + '?q=zzznomatch')
        assert response.context['events'].count() == 0


@pytest.mark.django_db
class TestEventDetailView:
    """Tests for the event detail page."""

    def test_detail_returns_200_for_valid_slug(self, client, event):
        response = client.get(reverse('events:detail', kwargs={'slug': event.slug}))
        assert response.status_code == 200

    def test_detail_returns_404_for_invalid_slug(self, client):
        response = client.get(reverse('events:detail', kwargs={'slug': 'does-not-exist'}))
        assert response.status_code == 404

    def test_detail_shows_event_name(self, client, event):
        response = client.get(reverse('events:detail', kwargs={'slug': event.slug}))
        assert event.name.encode() in response.content

    def test_is_registered_false_for_anonymous(self, client, event):
        response = client.get(reverse('events:detail', kwargs={'slug': event.slug}))
        assert response.context['is_registered'] is False

    def test_is_registered_true_for_registered_user(self, client, student_user, event):
        from conftest import EventRegistrationFactory
        EventRegistrationFactory(event=event, student=student_user)
        client.force_login(student_user)
        response = client.get(reverse('events:detail', kwargs={'slug': event.slug}))
        assert response.context['is_registered'] is True

    def test_schedule_items_in_context(self, client, event):
        EventScheduleFactory.create_batch(3, event=event)
        response = client.get(reverse('events:detail', kwargs={'slug': event.slug}))
        assert response.context['schedules'].count() == 3
