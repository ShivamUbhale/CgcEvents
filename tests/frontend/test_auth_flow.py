"""
Frontend E2E tests — Authentication flows (register, login, logout, profile).
"""
import pytest
from faker import Faker

fake = Faker()


def url(live_server, path=''):
    return f"{live_server.url}{path}"


# ─────────────────────────────────────────────
# REGISTER PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestRegisterPage:

    def test_register_page_loads(self, page, live_server):
        page.goto(url(live_server, '/accounts/register/'))
        assert 'Create Account' in page.content() or 'Register' in page.content()

    def test_register_form_fields_present(self, page, live_server):
        page.goto(url(live_server, '/accounts/register/'))
        assert page.locator('input[name="first_name"]').is_visible()
        assert page.locator('input[name="last_name"]').is_visible()
        assert page.locator('input[name="email"]').is_visible()
        assert page.locator('input[name="mobile"]').is_visible()
        assert page.locator('input[name="college_name"]').is_visible()
        assert page.locator('input[name="department"]').is_visible()
        assert page.locator('select[name="year"]').is_visible()
        assert page.locator('input[name="password1"]').is_visible()
        assert page.locator('input[name="password2"]').is_visible()

    def test_successful_registration_redirects_to_dashboard(self, page, live_server):
        email = fake.unique.email()
        page.goto(url(live_server, '/accounts/register/'))
        page.fill('input[name="first_name"]', 'Jane')
        page.fill('input[name="last_name"]', 'Playwright')
        page.fill('input[name="email"]', email)
        page.fill('input[name="mobile"]', '9876543210')
        page.fill('input[name="college_name"]', 'CGC')
        page.fill('input[name="department"]', 'CSE')
        page.select_option('select[name="year"]', '2')
        page.fill('input[name="password1"]', 'StrongPass@123')
        page.fill('input[name="password2"]', 'StrongPass@123')
        page.click('button[type="submit"]')
        page.wait_for_url('**/dashboard/**')
        assert '/dashboard/' in page.url

    def test_registration_with_duplicate_email_shows_error(self, page, live_server, student_credentials):
        email, _ = student_credentials
        page.goto(url(live_server, '/accounts/register/'))
        page.fill('input[name="first_name"]', 'Dup')
        page.fill('input[name="last_name"]', 'User')
        page.fill('input[name="email"]', email)
        page.fill('input[name="mobile"]', '9876543210')
        page.fill('input[name="college_name"]', 'CGC')
        page.fill('input[name="department"]', 'CSE')
        page.select_option('select[name="year"]', '1')
        page.fill('input[name="password1"]', 'StrongPass@123')
        page.fill('input[name="password2"]', 'StrongPass@123')
        page.click('button[type="submit"]')
        # Should stay on the register page with an error
        assert '/accounts/register/' in page.url
        assert 'already exists' in page.content().lower()

    def test_registration_with_invalid_mobile_shows_error(self, page, live_server):
        page.goto(url(live_server, '/accounts/register/'))
        page.fill('input[name="first_name"]', 'Test')
        page.fill('input[name="last_name"]', 'User')
        page.fill('input[name="email"]', fake.unique.email())
        page.fill('input[name="mobile"]', '123')  # too short
        page.fill('input[name="college_name"]', 'CGC')
        page.fill('input[name="department"]', 'CSE')
        page.select_option('select[name="year"]', '1')
        page.fill('input[name="password1"]', 'StrongPass@123')
        page.fill('input[name="password2"]', 'StrongPass@123')
        page.click('button[type="submit"]')
        assert '/accounts/register/' in page.url

    def test_register_link_to_login_works(self, page, live_server):
        page.goto(url(live_server, '/accounts/register/'))
        page.locator('a[href*="login"]').first.click()
        page.wait_for_url('**/accounts/login/**')
        assert '/accounts/login/' in page.url


# ─────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestLoginPage:

    def test_login_page_loads(self, page, live_server):
        page.goto(url(live_server, '/accounts/login/'))
        assert 'Sign In' in page.content()

    def test_login_form_fields_present(self, page, live_server):
        page.goto(url(live_server, '/accounts/login/'))
        assert page.locator('input[name="username"]').is_visible()
        assert page.locator('input[name="password"]').is_visible()
        assert page.locator('button[type="submit"]').is_visible()

    def test_successful_login_redirects_to_dashboard(self, page, live_server, student_credentials):
        email, password = student_credentials
        page.goto(url(live_server, '/accounts/login/'))
        page.fill('input[name="username"]', email)
        page.fill('input[name="password"]', password)
        page.click('button[type="submit"]')
        page.wait_for_url('**/dashboard/**')
        assert '/dashboard/' in page.url

    def test_wrong_password_shows_error(self, page, live_server, student_credentials):
        email, _ = student_credentials
        page.goto(url(live_server, '/accounts/login/'))
        page.fill('input[name="username"]', email)
        page.fill('input[name="password"]', 'wrongpassword')
        page.click('button[type="submit"]')
        # Should stay on login page
        assert '/accounts/login/' in page.url

    def test_nonexistent_email_shows_error(self, page, live_server):
        page.goto(url(live_server, '/accounts/login/'))
        page.fill('input[name="username"]', 'nobody@test.com')
        page.fill('input[name="password"]', 'anypassword')
        page.click('button[type="submit"]')
        assert '/accounts/login/' in page.url

    def test_login_link_to_register_works(self, page, live_server):
        page.goto(url(live_server, '/accounts/login/'))
        page.locator('a[href*="register"]').first.click()
        page.wait_for_url('**/accounts/register/**')
        assert '/accounts/register/' in page.url

    def test_forgot_password_link_works(self, page, live_server):
        page.goto(url(live_server, '/accounts/login/'))
        page.locator('a[href*="password-reset"]').click()
        page.wait_for_url('**/password-reset/**')
        assert '/password-reset/' in page.url


# ─────────────────────────────────────────────
# LOGOUT
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestLogout:

    def test_logout_redirects_to_home(self, logged_in_page, live_server):
        page = logged_in_page
        # Logout button is in the navbar (POST form)
        page.goto(url(live_server, '/dashboard/student/'))
        # Submit the logout form in the sidebar
        page.locator('form[action*="logout"] button[type="submit"]').first.click()
        page.wait_for_url(f'{live_server.url}/')
        assert page.url.rstrip('/') == live_server.url.rstrip('/')

    def test_after_logout_dashboard_redirects_to_login(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/dashboard/student/'))
        page.locator('form[action*="logout"] button[type="submit"]').first.click()
        page.wait_for_load_state('networkidle')
        # Now try to access dashboard — should redirect to login
        page.goto(url(live_server, '/dashboard/student/'))
        page.wait_for_url('**/login/**')
        assert '/login/' in page.url


# ─────────────────────────────────────────────
# PROFILE PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestProfilePage:

    def test_anonymous_user_redirected_to_login(self, page, live_server):
        page.goto(url(live_server, '/accounts/profile/'))
        page.wait_for_url('**/login/**')
        assert '/login/' in page.url

    def test_logged_in_user_sees_profile_page(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/accounts/profile/'))
        assert page.locator('body').is_visible()
        # Profile page should not be a login redirect
        assert '/login/' not in page.url

    def test_profile_form_has_required_fields(self, logged_in_page, live_server):
        page = logged_in_page
        page.goto(url(live_server, '/accounts/profile/'))
        assert page.locator('input[name="first_name"]').is_visible()
        assert page.locator('input[name="mobile"]').is_visible()


# ─────────────────────────────────────────────
# PASSWORD RESET PAGE
# ─────────────────────────────────────────────

@pytest.mark.django_db(transaction=True)
class TestPasswordResetPage:

    def test_password_reset_page_loads(self, page, live_server):
        page.goto(url(live_server, '/accounts/password-reset/'))
        assert 'Reset' in page.content()

    def test_password_reset_form_has_email_input(self, page, live_server):
        page.goto(url(live_server, '/accounts/password-reset/'))
        assert page.locator('input[name="email"]').is_visible()

    def test_password_reset_submit_redirects_to_done(self, page, live_server):
        page.goto(url(live_server, '/accounts/password-reset/'))
        page.fill('input[name="email"]', 'nobody@example.com')
        page.click('button[type="submit"]')
        page.wait_for_url('**/password-reset/done/**')
        assert '/done/' in page.url
