"""
Shared pytest fixtures and Factory Boy factories for the entire test suite.
"""
import os
# Allow synchronous DB operations inside async context (needed for pytest-playwright + pytest-django)
os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'

import pytest
import factory
from faker import Faker
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta

from apps.accounts.models import StudentProfile
from apps.events.models import Event, EventSchedule
from apps.registrations.models import EventRegistration
from apps.alerts.models import Alert, UserAlertRead
from apps.gallery.models import GalleryImage

fake = Faker()


# ─────────────────────────────────────────────
# FACTORIES
# ─────────────────────────────────────────────

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.LazyAttribute(lambda _: fake.unique.email())
    email = factory.LazyAttribute(lambda obj: obj.username)
    first_name = factory.LazyAttribute(lambda _: fake.first_name())
    last_name = factory.LazyAttribute(lambda _: fake.last_name())
    password = factory.PostGenerationMethodCall('set_password', 'testpass123')
    is_active = True


class AdminUserFactory(UserFactory):
    is_staff = True
    is_superuser = True


class StudentProfileFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = StudentProfile
        django_get_or_create = ('user',)

    user = factory.SubFactory(UserFactory)
    mobile = factory.LazyAttribute(lambda _: fake.numerify('##########'))
    college_name = factory.LazyAttribute(lambda _: fake.company())
    department = factory.LazyAttribute(lambda _: fake.random_element(['CSE', 'ECE', 'ME', 'CE']))
    year = factory.LazyAttribute(lambda _: fake.random_element(['1', '2', '3', '4']))


class EventFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Event

    name = factory.LazyAttribute(lambda _: fake.unique.catch_phrase())
    description = factory.LazyAttribute(lambda _: fake.paragraph())
    date = factory.LazyAttribute(lambda _: date.today() + timedelta(days=7))
    time = factory.LazyAttribute(lambda _: fake.time_object())
    venue = factory.LazyAttribute(lambda _: fake.address())
    event_type = 'technical'
    registration_deadline = factory.LazyAttribute(
        lambda _: timezone.now() + timedelta(days=5)
    )
    organizer_name = factory.LazyAttribute(lambda _: fake.name())
    status = 'upcoming'
    is_registration_open = True
    created_by = factory.SubFactory(AdminUserFactory)


class EventScheduleFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = EventSchedule

    event = factory.SubFactory(EventFactory)
    title = factory.LazyAttribute(lambda _: fake.sentence(nb_words=4))
    start_time = factory.LazyAttribute(lambda _: fake.time_object())
    order = factory.Sequence(lambda n: n)


class EventRegistrationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = EventRegistration

    event = factory.SubFactory(EventFactory)
    student = factory.SubFactory(UserFactory)
    full_name = factory.LazyAttribute(lambda obj: obj.student.get_full_name())
    email = factory.LazyAttribute(lambda obj: obj.student.email)
    mobile = factory.LazyAttribute(lambda _: fake.numerify('##########'))
    college = factory.LazyAttribute(lambda _: fake.company())
    department = 'CSE'
    year = '2nd Year'
    status = 'confirmed'


class AlertFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Alert

    title = factory.LazyAttribute(lambda _: fake.sentence(nb_words=5))
    message = factory.LazyAttribute(lambda _: fake.paragraph())
    alert_type = 'info'
    is_active = True
    created_by = factory.SubFactory(AdminUserFactory)


class GalleryImageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = GalleryImage

    image = factory.django.ImageField(filename='test.jpg')
    caption = factory.LazyAttribute(lambda _: fake.sentence())
    uploaded_by = factory.SubFactory(AdminUserFactory)
    is_featured = False


# ─────────────────────────────────────────────
# PYTEST FIXTURES
# ─────────────────────────────────────────────

@pytest.fixture
def student_user(db):
    """A regular student user with a profile."""
    user = UserFactory()
    StudentProfileFactory(user=user)
    return user


@pytest.fixture
def admin_user(db):
    """A staff/admin user."""
    return AdminUserFactory()


@pytest.fixture
def event(db):
    """A standard upcoming event."""
    return EventFactory()


@pytest.fixture
def past_deadline_event(db):
    """An event whose registration deadline has passed."""
    return EventFactory(
        registration_deadline=timezone.now() - timedelta(days=1),
        is_registration_open=True,
    )


@pytest.fixture
def alert(db):
    """An active alert."""
    return AlertFactory()


@pytest.fixture
def client_logged_in(client, student_user):
    """Django test client authenticated as a student."""
    client.force_login(student_user)
    return client


@pytest.fixture
def admin_client_logged_in(client, admin_user):
    """Django test client authenticated as admin."""
    client.force_login(admin_user)
    return client
