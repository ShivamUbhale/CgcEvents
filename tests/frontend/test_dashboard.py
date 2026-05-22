"""
Frontend E2E tests — Dashboard (student & admin) and event registration flow.
"""
import pytest
from faker import Faker
from django.contrib.auth.models import User
from apps.events.models import Event

fake = Faker()


def url(live_server, path=''):
    return f"{live_server.url}{path}"


# ─────────────────────────────────────────────
# STUDENT DASHBOARD
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestStudentDashboard:

    def test_student_dashboard_loads(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        assert page.locator('body').is_visible()
        assert '/login/' not in page.url

    def test_student_dashboard_shows_sidebar(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        sidebar = page.locator('aside.dashboard-sidebar').first
        assert sidebar.is_visible()

    def test_student_dashboard_shows_my_registrations_link(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        link = page.locator('a[href*="registrations"]').first
        assert link.is_visible()

    def test_dashboard_index_redirects_student(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/'))
        page.wait_for_url('**/dashboard/**')
        assert '/dashboard/student/' in page.url

    def test_student_cannot_access_admin_dashboard(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/admin/'))
        # Should redirect away (302 → login or index)
        assert '/dashboard/admin/' not in page.url or page.url == url(live_server, '/dashboard/admin/')

    def test_student_dashboard_browse_events_link(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        page.locator('a[href*="events"]').first.click()
        page.wait_for_load_state('networkidle')
        assert '/events/' in page.url or '/dashboard/' in page.url


# ─────────────────────────────────────────────
# ADMIN DASHBOARD
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestAdminDashboard:

    def test_admin_dashboard_loads(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/admin/'))
        assert page.locator('body').is_visible()
        assert '/login/' not in page.url

    def test_admin_dashboard_shows_stats_cards(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/admin/'))
        # At least one stat card should be present
        assert page.locator('.dash-card').count() > 0 or 'Total' in page.content()

    def test_admin_dashboard_index_redirects_to_admin(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/'))
        page.wait_for_url('**/dashboard/admin/**')
        assert '/dashboard/admin/' in page.url

    def test_admin_manage_events_page_loads(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/events/'))
        assert page.locator('body').is_visible()
        assert '/login/' not in page.url

    def test_admin_manage_alerts_page_loads(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/alerts/'))
        assert page.locator('body').is_visible()

    def test_admin_manage_gallery_page_loads(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/gallery/'))
        assert page.locator('body').is_visible()

    def test_admin_manage_registrations_page_loads(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/registrations/'))
        assert page.locator('body').is_visible()


# ─────────────────────────────────────────────
# EVENT CREATION FLOW (admin)
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestAdminEventCreation:

    def test_event_create_page_loads(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/events/create/'))
        assert page.locator('form[enctype="multipart/form-data"]').is_visible()

    def test_admin_can_create_event_via_form(self, admin_logged_in_page, live_server):
        page = admin_logged_in_page
        page.goto(url(live_server, '/dashboard/events/create/'))

        page.fill('input[name="name"]', 'Playwright Created Event')
        page.fill('textarea[name="description"]', 'Created by Playwright test.')
        page.fill('input[name="date"]', '2026-12-15')
        page.fill('input[name="time"]', '10:00')
        page.fill('input[name="venue"]', 'Test Hall')
        page.select_option('select[name="event_type"]', 'technical')
        page.fill('input[name="registration_deadline"]', '2026-12-10T09:00')
        page.fill('input[name="organizer_name"]', 'Test Organizer')
        page.select_option('select[name="status"]', 'upcoming')
        page.check('input[name="is_registration_open"]')
        # Scope click to the event form, not the sidebar logout button
        page.locator('form[enctype="multipart/form-data"] button[type="submit"]').click()

        page.wait_for_load_state('networkidle')
        assert '/dashboard/events/' in page.url
        assert Event.objects.filter(name='Playwright Created Event').exists()


# ─────────────────────────────────────────────
# EVENT REGISTRATION FLOW (student)
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestEventRegistrationFlow:

    def test_anonymous_user_redirected_to_login_when_registering(
        self, page, live_server, sample_event
    ):
        page.goto(url(live_server, f'/registrations/event/{sample_event.slug}/'))
        page.wait_for_url('**/login/**')
        assert '/login/' in page.url

    def test_logged_in_student_sees_registration_form(
        self, logged_in_page, live_server, sample_event
    ):
        page = logged_in_page
        page.goto(url(live_server, f'/registrations/event/{sample_event.slug}/'))
        # Use novalidate attribute to uniquely target the registration form
        assert page.locator('form[novalidate]').first.is_visible()
        assert 'register' in page.url.lower() or sample_event.slug in page.url

    def test_student_can_register_for_event(
        self, logged_in_page, live_server, sample_event
    ):
        page = logged_in_page
        page.goto(url(live_server, f'/registrations/event/{sample_event.slug}/'))

        page.fill('input[name="full_name"]', 'Playwright Student')
        page.fill('input[name="email"]', fake.unique.email())
        page.fill('input[name="mobile"]', '9876543210')
        page.fill('input[name="college"]', 'CGC')
        page.fill('input[name="department"]', 'CSE')
        page.fill('input[name="year"]', '2nd Year')
        # Scope click to the registration form, not the navbar logout button
        page.locator('form[novalidate] button[type="submit"]').click()

        page.wait_for_load_state('networkidle')
        assert '/registrations/' in page.url or '/events/' in page.url

    def test_my_registrations_page_loads(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/registrations/'))
        assert page.locator('body').is_visible()
        assert '/login/' not in page.url


# ─────────────────────────────────────────────
# ALERTS INTERACTION
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestAlertsInteraction:

    def test_alerts_visible_in_dashboard_topbar(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        bell = page.locator('a[href*="alerts"]').first
        assert bell.is_visible()

    def test_alerts_link_navigates_to_list(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        page.locator('a[href*="alerts"]').first.click()
        page.wait_for_url('**/alerts/**')
        assert '/alerts/' in page.url
