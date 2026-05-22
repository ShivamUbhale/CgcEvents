"""
Shared fixtures for Playwright frontend / E2E tests.
Each test gets a fresh Django live server (pytest-django) and a Playwright page.
"""
import pytest
from faker import Faker
from django.contrib.auth.models import User
from apps.accounts.models import StudentProfile
from apps.events.models import Event
from apps.alerts.models import Alert

fake = Faker()


# ── helpers ──────────────────────────────────────────────────────────────────

def _base(live_server, path=''):
    return f"{live_server.url}{path}"


# ── shared fixtures ──────────────────────────────────────────────────────────

@pytest.fixture(scope='function')
def student_credentials(db):
    """Create a student user and return (email, password)."""
    email = fake.unique.email()
    password = 'TestPass@9876'
    user = User.objects.create_user(
        username=email, email=email, password=password,
        first_name=fake.first_name(), last_name=fake.last_name(),
    )
    StudentProfile.objects.get_or_create(
        user=user,
        defaults={
            'mobile': '9876543210',
            'college_name': 'CGC',
            'department': 'CSE',
            'year': '2',
        }
    )
    return email, password


@pytest.fixture(scope='function')
def admin_credentials(db):
    """Create an admin user and return (email, password)."""
    email = fake.unique.email()
    password = 'AdminPass@9876'
    User.objects.create_user(
        username=email, email=email, password=password,
        first_name='Admin', last_name='User',
        is_staff=True, is_superuser=True,
    )
    return email, password


@pytest.fixture(scope='function')
def sample_event(db):
    """Create a published upcoming event."""
    from django.utils import timezone
    from datetime import date, timedelta
    admin = User.objects.create_user(
        username=fake.unique.email(), password='pass',
        is_staff=True,
    )
    return Event.objects.create(
        name='Test Hackathon 2026',
        description='A test event description.',
        date=date.today() + timedelta(days=7),
        time='10:00:00',
        venue='Main Hall',
        event_type='hackathon',
        registration_deadline=timezone.now() + timedelta(days=5),
        organizer_name='CGC Admin',
        status='upcoming',
        is_registration_open=True,
        created_by=admin,
    )


@pytest.fixture(scope='function')
def logged_in_page(page, live_server, student_credentials):
    """Return a Playwright page that is already logged in as a student."""
    email, password = student_credentials
    page.goto(_base(live_server, '/accounts/login/'))
    page.fill('input[name="username"]', email)
    page.fill('input[name="password"]', password)
    page.click('button[type="submit"]')
    page.wait_for_url(f'{live_server.url}/**')
    return page


@pytest.fixture(scope='function')
def admin_logged_in_page(page, live_server, admin_credentials):
    """Return a Playwright page logged in as admin."""
    email, password = admin_credentials
    page.goto(_base(live_server, '/accounts/login/'))
    page.fill('input[name="username"]', email)
    page.fill('input[name="password"]', password)
    page.click('button[type="submit"]')
    page.wait_for_url(f'{live_server.url}/**')
    return page
