"""
Tests for the alerts app.
Covers: Alert model, UserAlertRead model, views, context processor.
Uses: pytest, Django TestCase, unittest, Factory Boy, Faker.
"""
import unittest
import pytest
import json
from faker import Faker
from datetime import timedelta
from django.test import TestCase, RequestFactory
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import AnonymousUser

from apps.alerts.models import Alert, UserAlertRead
from apps.alerts.context_processors import unread_alerts_count
from conftest import AlertFactory, UserFactory, AdminUserFactory

fake = Faker()


# ─────────────────────────────────────────────
# MODEL UNIT TESTS  (unittest — no DB)
# ─────────────────────────────────────────────

class TestAlertModelProperties(unittest.TestCase):
    """Pure unit tests for Alert model properties."""

    def _make_alert(self, **kwargs):
        a = Alert.__new__(Alert)
        a.__dict__.update(dict(
            title='Test Alert',
            alert_type='info',
            expires_at=None,
        ))
        a.__dict__.update(kwargs)
        return a

    def test_is_expired_false_when_no_expiry(self):
        alert = self._make_alert(expires_at=None)
        self.assertFalse(alert.is_expired)

    def test_is_expired_true_when_past(self):
        alert = self._make_alert(expires_at=timezone.now() - timedelta(hours=1))
        self.assertTrue(alert.is_expired)

    def test_is_expired_false_when_future(self):
        alert = self._make_alert(expires_at=timezone.now() + timedelta(hours=1))
        self.assertFalse(alert.is_expired)

    def test_alert_icon_mapping(self):
        icons = {
            'info': 'bi-info-circle',
            'warning': 'bi-exclamation-triangle',
            'success': 'bi-check-circle',
            'danger': 'bi-x-circle',
            'event': 'bi-calendar-event',
        }
        for alert_type, expected_icon in icons.items():
            alert = self._make_alert(alert_type=alert_type)
            self.assertEqual(alert.alert_icon, expected_icon)

    def test_str_is_title(self):
        alert = self._make_alert()
        alert.title = 'Important Notice'
        self.assertEqual(str(alert), 'Important Notice')


# ─────────────────────────────────────────────
# MODEL DB TESTS  (Django TestCase)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestUserAlertReadModel(TestCase):
    """Test UserAlertRead unique constraint and creation."""

    def test_mark_read_creates_record(self):
        user = UserFactory()
        alert = AlertFactory()
        UserAlertRead.objects.create(user=user, alert=alert)
        self.assertEqual(UserAlertRead.objects.filter(user=user, alert=alert).count(), 1)

    def test_unique_constraint_prevents_duplicate(self):
        from django.db import IntegrityError
        user = UserFactory()
        alert = AlertFactory()
        UserAlertRead.objects.create(user=user, alert=alert)
        with self.assertRaises(IntegrityError):
            UserAlertRead.objects.create(user=user, alert=alert)

    def test_get_or_create_is_idempotent(self):
        user = UserFactory()
        alert = AlertFactory()
        obj1, created1 = UserAlertRead.objects.get_or_create(user=user, alert=alert)
        obj2, created2 = UserAlertRead.objects.get_or_create(user=user, alert=alert)
        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(obj1.pk, obj2.pk)


# ─────────────────────────────────────────────
# CONTEXT PROCESSOR TESTS  (pytest)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestUnreadAlertsContextProcessor:
    """Tests for the unread_alerts_count context processor."""

    def test_returns_zero_for_anonymous_user(self, db):
        factory = RequestFactory()
        request = factory.get('/')
        request.user = AnonymousUser()
        ctx = unread_alerts_count(request)
        assert ctx['unread_alerts_count'] == 0

    def test_returns_correct_count_for_authenticated_user(self, db):
        factory = RequestFactory()
        request = factory.get('/')
        user = UserFactory()
        request.user = user
        AlertFactory.create_batch(3, is_active=True)
        AlertFactory(is_active=False)
        ctx = unread_alerts_count(request)
        assert ctx['unread_alerts_count'] == 3

    def test_excludes_read_alerts_from_count(self, db):
        factory = RequestFactory()
        request = factory.get('/')
        user = UserFactory()
        request.user = user
        alerts = AlertFactory.create_batch(4, is_active=True)
        UserAlertRead.objects.create(user=user, alert=alerts[0])
        ctx = unread_alerts_count(request)
        assert ctx['unread_alerts_count'] == 3


# ─────────────────────────────────────────────
# VIEW TESTS  (pytest-django)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestAlertListView:
    """Tests for the public alert list view."""

    def test_returns_200_for_anonymous(self, client, alert):
        response = client.get(reverse('alerts:list'))
        assert response.status_code == 200

    def test_only_active_alerts_shown(self, client, db):
        AlertFactory(is_active=True)
        AlertFactory(is_active=False)
        response = client.get(reverse('alerts:list'))
        alerts = response.context['alerts']
        assert all(a.is_active for a in alerts)

    def test_read_alert_ids_empty_for_anonymous(self, client, alert):
        response = client.get(reverse('alerts:list'))
        assert response.context['read_alert_ids'] == []

    def test_read_alert_ids_populated_for_logged_in_user(self, client, student_user, alert):
        UserAlertRead.objects.create(user=student_user, alert=alert)
        client.force_login(student_user)
        response = client.get(reverse('alerts:list'))
        assert alert.pk in response.context['read_alert_ids']


@pytest.mark.django_db
class TestMarkAlertReadView:
    """Tests for mark-read endpoint."""

    def test_anonymous_user_redirected(self, client, alert):
        response = client.post(
            reverse('alerts:mark_read', kwargs={'pk': alert.pk})
        )
        assert response.status_code == 302

    def test_marks_alert_read_for_logged_in_user(self, client, student_user, alert):
        client.force_login(student_user)
        response = client.post(
            reverse('alerts:mark_read', kwargs={'pk': alert.pk})
        )
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['status'] == 'ok'
        assert UserAlertRead.objects.filter(user=student_user, alert=alert).exists()

    def test_calling_twice_is_idempotent(self, client, student_user, alert):
        client.force_login(student_user)
        url = reverse('alerts:mark_read', kwargs={'pk': alert.pk})
        client.post(url)
        response = client.post(url)
        assert response.status_code == 200
        assert UserAlertRead.objects.filter(user=student_user, alert=alert).count() == 1

    def test_get_method_returns_405(self, client, student_user, alert):
        client.force_login(student_user)
        response = client.get(
            reverse('alerts:mark_read', kwargs={'pk': alert.pk})
        )
        assert response.status_code == 405


@pytest.mark.django_db
class TestMarkAllReadView:
    """Tests for mark-all-read endpoint."""

    def test_marks_all_active_alerts_as_read(self, client, student_user, db):
        client.force_login(student_user)
        alerts = AlertFactory.create_batch(3, is_active=True)
        response = client.post(reverse('alerts:mark_all_read'))
        assert response.status_code == 200
        for a in alerts:
            assert UserAlertRead.objects.filter(user=student_user, alert=a).exists()

    def test_anonymous_user_redirected(self, client):
        response = client.post(reverse('alerts:mark_all_read'))
        assert response.status_code == 302
