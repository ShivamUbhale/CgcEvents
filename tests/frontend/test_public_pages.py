"""
Frontend E2E tests — Public pages (no login required).
Tests: home, events list, event detail, gallery, alerts, 404.
"""
import pytest
from faker import Faker

fake = Faker()


def url(live_server, path=''):
    return f"{live_server.url}{path}"


# ─────────────────────────────────────────────
# HOME PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestHomePage:

    def test_home_page_loads(self, page, live_server):
        page.goto(url(live_server, '/'))
        assert page.title() != ''
        assert 'CGCEventHub' in page.title()

    def test_home_shows_hero_heading(self, page, live_server):
        page.goto(url(live_server, '/'))
        heading = page.locator('h1.hero-heading').first
        assert heading.is_visible()

    def test_home_navbar_links_visible(self, page, live_server):
        page.goto(url(live_server, '/'))
        # At least the Events nav link should be visible on desktop
        events_link = page.locator('a.nav-link-custom', has_text='Events').first
        assert events_link.is_visible()

    def test_home_get_started_button_visible_when_anonymous(self, page, live_server):
        page.goto(url(live_server, '/'))
        btn = page.locator('a.btn', has_text='Get Started').first
        assert btn.is_visible()

    def test_home_get_started_navigates_to_register(self, page, live_server):
        page.goto(url(live_server, '/'))
        page.locator('a.btn', has_text='Get Started').first.click()
        page.wait_for_url('**/accounts/register/**')
        assert '/accounts/register/' in page.url

    def test_home_join_free_button_navigates_to_register(self, page, live_server):
        page.goto(url(live_server, '/'))
        page.locator('a[href*="register"]').first.click()
        assert '/accounts/register/' in page.url

    def test_home_explore_events_button_navigates(self, page, live_server):
        page.goto(url(live_server, '/'))
        page.locator('a[href*="events"]').first.click()
        page.wait_for_load_state('networkidle')
        assert '/events/' in page.url


# ─────────────────────────────────────────────
# EVENTS LIST PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestEventListPage:

    def test_events_page_loads(self, page, live_server):
        page.goto(url(live_server, '/events/'))
        assert page.title() != ''

    def test_events_page_shows_filter_chips(self, page, live_server):
        page.goto(url(live_server, '/events/'))
        # Filter area exists (All/Upcoming/Live/Completed chips)
        assert page.locator('a.filter-chip').count() > 0

    def test_event_search_box_submits(self, page, live_server, sample_event):
        page.goto(url(live_server, '/events/'))
        page.fill('input[name="q"]', 'hackathon')
        page.keyboard.press('Enter')
        page.wait_for_load_state('networkidle')
        assert 'q=hackathon' in page.url

    def test_event_card_links_to_detail(self, page, live_server, sample_event):
        page.goto(url(live_server, '/events/'))
        # At least one event card link should be present
        link = page.locator(f'a[href*="/{sample_event.slug}/"]').first
        assert link.is_visible()

    def test_status_filter_updates_url(self, page, live_server):
        page.goto(url(live_server, '/events/'))
        page.locator('a.filter-chip', has_text='Upcoming').first.click()
        page.wait_for_load_state('networkidle')
        assert 'status=upcoming' in page.url


# ─────────────────────────────────────────────
# EVENT DETAIL PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestEventDetailPage:

    def test_event_detail_loads(self, page, live_server, sample_event):
        page.goto(url(live_server, f'/events/{sample_event.slug}/'))
        assert sample_event.name in page.title() or sample_event.name in page.content()

    def test_event_detail_shows_venue(self, page, live_server, sample_event):
        page.goto(url(live_server, f'/events/{sample_event.slug}/'))
        assert 'Main Hall' in page.content()

    def test_event_detail_login_button_for_anonymous(self, page, live_server, sample_event):
        page.goto(url(live_server, f'/events/{sample_event.slug}/'))
        # Should show login prompt or login button for anonymous users
        assert 'login' in page.content().lower() or 'sign in' in page.content().lower()

    def test_404_page_for_invalid_slug(self, page, live_server):
        response = page.goto(url(live_server, '/events/this-slug-does-not-exist-xyz/'))
        assert response.status == 404


# ─────────────────────────────────────────────
# GALLERY PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestGalleryPage:

    def test_gallery_page_loads(self, page, live_server):
        page.goto(url(live_server, '/gallery/'))
        assert page.locator('body').is_visible()

    def test_gallery_has_filter_chips(self, page, live_server, db):
        # Create an event with a gallery image (using SimpleUploadedFile) so filter bar appears
        from django.contrib.auth.models import User
        from django.core.files.uploadedfile import SimpleUploadedFile
        from apps.events.models import Event
        from apps.gallery.models import GalleryImage
        import datetime
        # Minimal 1x1 red GIF (valid image file, no Pillow needed for storage)
        tiny_gif = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00'
            b'\xff\x00\x00\x00\x00\x00\x21\xf9\x04\x00\x00\x00\x00\x00'
            b'\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b'
        )
        admin = User.objects.create_superuser('gallerytest_admin', 'g@test.com', 'pass')
        ev = Event.objects.create(
            name='Gallery Test Event',
            description='Test',
            date=datetime.date.today(),
            time=datetime.time(10, 0),
            venue='Hall',
            event_type='cultural',
            organizer_name='Org',
            status='completed',
            registration_deadline=datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc),
            created_by=admin,
        )
        img_file = SimpleUploadedFile('test.gif', tiny_gif, content_type='image/gif')
        GalleryImage.objects.create(event=ev, image=img_file, caption='Test')
        page.goto(url(live_server, '/gallery/'))
        all_chip = page.locator('a.filter-chip', has_text='All Events').first
        assert all_chip.is_visible()


# ─────────────────────────────────────────────
# ALERTS PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestAlertsPage:

    def test_alerts_page_loads(self, page, live_server):
        page.goto(url(live_server, '/alerts/'))
        assert page.locator('body').is_visible()

    def test_alerts_page_anonymous_access(self, page, live_server):
        # Alerts page is public
        response = page.goto(url(live_server, '/alerts/'))
        assert response.status == 200


# ─────────────────────────────────────────────
# NAVIGATION
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestNavigation:

    def test_logo_links_to_home(self, page, live_server):
        page.goto(url(live_server, '/events/'))
        page.locator('a.navbar-brand-custom').click()
        page.wait_for_url(f'{live_server.url}/')
        assert page.url.rstrip('/') == live_server.url.rstrip('/')

    def test_navbar_events_link(self, page, live_server):
        page.goto(url(live_server, '/'))
        page.locator('a.nav-link-custom', has_text='Events').first.click()
        page.wait_for_url('**/events/**')
        assert '/events/' in page.url

    def test_navbar_gallery_link(self, page, live_server):
        page.goto(url(live_server, '/'))
        page.locator('a.nav-link-custom', has_text='Gallery').first.click()
        page.wait_for_url('**/gallery/**')
        assert '/gallery/' in page.url

    def test_login_link_in_navbar(self, page, live_server):
        page.goto(url(live_server, '/'))
        page.locator('a.btn-nav-ghost', has_text='Login').click()
        page.wait_for_url('**/accounts/login/**')
        assert '/accounts/login/' in page.url
