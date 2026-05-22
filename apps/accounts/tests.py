"""
Tests for the accounts app.
Covers: models, forms, views (register, login, logout, profile).
Uses: pytest, Django TestCase, unittest, Factory Boy, Faker.
"""
import unittest
import pytest
from faker import Faker
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

from apps.accounts.models import StudentProfile
from apps.accounts.forms import StudentRegistrationForm, CustomLoginForm
from conftest import UserFactory, StudentProfileFactory, AdminUserFactory

fake = Faker()


# ─────────────────────────────────────────────
# MODEL TESTS  (unittest.TestCase)
# ─────────────────────────────────────────────

class TestStudentProfileModel(unittest.TestCase):
    """Unit tests for StudentProfile model properties (no DB)."""

    def setUp(self):
        self.user = User(first_name='Alice', last_name='Smith', username='alice@test.com')
        self.profile = StudentProfile(
            user=self.user,
            mobile='9876543210',
            college_name='CGC',
            department='CSE',
            year='2',
        )

    def test_full_name_property(self):
        self.assertEqual(self.profile.full_name, 'Alice Smith')

    def test_str_representation(self):
        self.assertIn('CGC', str(self.profile))

    def test_year_choices_valid(self):
        valid_years = [c[0] for c in StudentProfile.YEAR_CHOICES]
        self.assertIn('1', valid_years)
        self.assertIn('alumni', valid_years)


# ─────────────────────────────────────────────
# FORM TESTS  (Django TestCase)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestStudentRegistrationForm(TestCase):
    """Tests for the StudentRegistrationForm."""

    def _valid_data(self, **overrides):
        email = fake.unique.email()
        data = {
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': email,
            'mobile': '9876543210',
            'college_name': 'CGC',
            'department': 'CSE',
            'year': '2',
            'password1': 'StrongPass@123',
            'password2': 'StrongPass@123',
        }
        data.update(overrides)
        return data

    def test_valid_form_is_valid(self):
        form = StudentRegistrationForm(data=self._valid_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_duplicate_email_is_rejected(self):
        email = fake.unique.email()
        UserFactory(email=email, username=email)
        form = StudentRegistrationForm(data=self._valid_data(email=email))
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_short_mobile_is_rejected(self):
        form = StudentRegistrationForm(data=self._valid_data(mobile='12345'))
        self.assertFalse(form.is_valid())
        self.assertIn('mobile', form.errors)

    def test_non_digit_mobile_is_rejected(self):
        form = StudentRegistrationForm(data=self._valid_data(mobile='98abc43210'))
        self.assertFalse(form.is_valid())
        self.assertIn('mobile', form.errors)

    def test_password_mismatch_is_rejected(self):
        form = StudentRegistrationForm(
            data=self._valid_data(password1='Pass@123', password2='Different@123')
        )
        self.assertFalse(form.is_valid())

    def test_save_sets_username_to_email(self):
        data = self._valid_data()
        form = StudentRegistrationForm(data=data)
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.username, data['email'])


# ─────────────────────────────────────────────
# VIEW TESTS  (pytest-django)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestRegisterView:
    """Tests for the student registration view."""

    def test_get_register_page_returns_200(self, client):
        response = client.get(reverse('accounts:register'))
        assert response.status_code == 200
        assert b'register' in response.content.lower()

    def test_authenticated_user_is_redirected(self, client_logged_in):
        response = client_logged_in.get(reverse('accounts:register'))
        assert response.status_code == 302

    def test_successful_registration_creates_user_and_profile(self, client):
        email = fake.unique.email()
        data = {
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': email,
            'mobile': '9876543210',
            'college_name': 'CGC',
            'department': 'CSE',
            'year': '2',
            'password1': 'StrongPass@123',
            'password2': 'StrongPass@123',
        }
        response = client.post(reverse('accounts:register'), data)
        assert response.status_code == 302  # redirect after success
        user = User.objects.get(email=email)
        assert StudentProfile.objects.filter(user=user).count() == 1

    def test_registration_profile_has_correct_data(self, client):
        email = fake.unique.email()
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': email,
            'mobile': '9876543210',
            'college_name': 'Test College',
            'department': 'ECE',
            'year': '3',
            'password1': 'StrongPass@123',
            'password2': 'StrongPass@123',
        }
        client.post(reverse('accounts:register'), data)
        profile = StudentProfile.objects.get(user__email=email)
        assert profile.mobile == '9876543210'
        assert profile.college_name == 'Test College'
        assert profile.department == 'ECE'
        assert profile.year == '3'

    def test_duplicate_email_shows_form_error(self, client, student_user):
        data = {
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': student_user.email,
            'mobile': '9876543210',
            'college_name': 'CGC',
            'department': 'CSE',
            'year': '1',
            'password1': 'StrongPass@123',
            'password2': 'StrongPass@123',
        }
        response = client.post(reverse('accounts:register'), data)
        assert response.status_code == 200  # re-rendered with errors
        assert b'already exists' in response.content.lower()

    def test_no_duplicate_profile_created(self, client):
        """Regression test: signal + view must not create two profiles."""
        email = fake.unique.email()
        data = {
            'first_name': fake.first_name(),
            'last_name': fake.last_name(),
            'email': email,
            'mobile': '9876543210',
            'college_name': 'CGC',
            'department': 'CSE',
            'year': '2',
            'password1': 'StrongPass@123',
            'password2': 'StrongPass@123',
        }
        client.post(reverse('accounts:register'), data)
        user = User.objects.get(email=email)
        assert StudentProfile.objects.filter(user=user).count() == 1


@pytest.mark.django_db
class TestLoginView:
    """Tests for the student login view."""

    def test_get_login_page_returns_200(self, client):
        response = client.get(reverse('accounts:login'))
        assert response.status_code == 200

    def test_valid_credentials_log_in_user(self, client, student_user):
        response = client.post(reverse('accounts:login'), {
            'username': student_user.email,
            'password': 'testpass123',
        })
        assert response.status_code == 302
        assert '_auth_user_id' in client.session

    def test_invalid_password_stays_on_login(self, client, student_user):
        response = client.post(reverse('accounts:login'), {
            'username': student_user.email,
            'password': 'wrongpassword',
        })
        assert response.status_code == 200
        assert '_auth_user_id' not in client.session

    def test_authenticated_user_is_redirected(self, client_logged_in):
        response = client_logged_in.get(reverse('accounts:login'))
        assert response.status_code == 302


@pytest.mark.django_db
class TestLogoutView:
    """Tests for the logout view."""

    def test_logout_ends_session(self, client_logged_in):
        client_logged_in.post(reverse('accounts:logout'))
        assert '_auth_user_id' not in client_logged_in.session

    def test_logout_redirects_to_home(self, client_logged_in):
        response = client_logged_in.post(reverse('accounts:logout'))
        assert response.status_code == 302


@pytest.mark.django_db
class TestProfileView:
    """Tests for the profile view."""

    def test_unauthenticated_user_redirected(self, client):
        response = client.get(reverse('accounts:profile'))
        assert response.status_code == 302
        assert '/login' in response['Location']

    def test_authenticated_user_sees_profile_page(self, client_logged_in):
        response = client_logged_in.get(reverse('accounts:profile'))
        assert response.status_code == 200

    def test_profile_update_saves_changes(self, client, student_user):
        client.force_login(student_user)
        response = client.post(reverse('accounts:profile'), {
            'first_name': 'Updated',
            'last_name': 'Name',
            'email': student_user.email,
            'mobile': '9999999999',
            'college_name': 'New College',
            'department': 'ME',
            'year': '4',
        })
        assert response.status_code == 302
        student_user.refresh_from_db()
        assert student_user.first_name == 'Updated'
