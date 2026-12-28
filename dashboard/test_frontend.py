"""Template-only tests for the Dashboard frontend (fixture routes, fake data).
They do not test persistence or real permissions."""
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render
from django.test import TestCase, override_settings
from django.urls import include, path, reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

User = get_user_model()
ROLES = [('student', 'Student'), ('page', 'Page / Organisation'), ('admin', 'Admin')]
STATE = {'users': [], 'reports': [], 'pending': [], 'stats': {}}


class FakeUser:
    def __init__(self, pk, email, role='student', is_verified=False, is_active=True):
        self.id = self.pk = pk
        self.email = email
        self.role = role
        self.is_verified = is_verified
        self.is_active = is_active
        self.date_joined = timezone.now()

    def get_role_display(self):
        return dict(ROLES)[self.role]


def fake_report(pk, title='Camera', details='Looks fake', hidden=False):
    return SimpleNamespace(
        id=pk, details=details, created_at=timezone.now(),
        listing=SimpleNamespace(id=pk, title=title, is_approved=not hidden),
        reporter=SimpleNamespace(email='reporter@example.com'),
        get_reason_display=lambda: 'Scam or fraud')


def overview(request):
    return render(request, 'dashboard/overview.html', {
        'stats': STATE['stats'], 'pending_pages': STATE['pending'],
        'recent_reports': STATE['reports'][:5]})


def users(request):
    items = list(STATE['users'])
    search = request.GET.get('search', '').strip()
    role = request.GET.get('role', '')
    if search:
        items = [u for u in items if search.lower() in u.email.lower()]
    if role:
        items = [u for u in items if u.role == role]
    return render(request, 'dashboard/users.html', {
        'users': items, 'search': search, 'active_role': role, 'roles': ROLES})


def reports(request):
    return render(request, 'dashboard/reports.html', {'reports': STATE['reports']})


@require_POST
def action(request, **kwargs):
    return redirect('dashboard:overview')


dashboard_patterns = [
    path('', overview, name='overview'),
    path('users/', users, name='users'),
    path('users/<int:user_id>/verify/', action, name='user_verify'),
    path('users/<int:user_id>/toggle/', action, name='user_toggle'),
    path('reports/', reports, name='reports'),
    path('reports/<int:report_id>/dismiss/', action, name='report_dismiss'),
    path('reports/<int:report_id>/hide/', action, name='report_hide'),
]

urlpatterns = [
    path('users/', include('users.urls')),
    path('', include('feed.urls')),
    path('messages/', include('messaging.urls')),
    path('resources/', include('resources.urls')),
    path('dashboard/', include((dashboard_patterns, 'dashboard'))),
]


def make_user(email, role):
    user = User(email=email)
    if hasattr(user, 'role'):
        user.role = role
    user.set_password('pass12345')
    user.save()
    return user


@override_settings(ROOT_URLCONF='dashboard.test_frontend')
class DashboardFrontendTests(TestCase):
    def setUp(self):
        self.admin = make_user('admin@example.com', 'admin')
        self.student = make_user('student@example.com', 'student')
        self.client.force_login(self.admin)
        self.other = FakeUser(901, 'other@example.com')
        self.org = FakeUser(902, 'org@example.com', role='page', is_verified=False)
        self.me = FakeUser(self.admin.id, 'admin@example.com', role='admin')
        STATE.update(
            users=[self.me, self.other, self.org], pending=[self.org],
            reports=[fake_report(7)],
            stats={'users': 12, 'students': 9, 'pages': 2, 'posts': 40, 'events': 3,
                   'listings': 8, 'resources': 5, 'open_reports': 3})

    # ----- overview -----
    def test_overview_shows_stats(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'Campus dashboard')
        self.assertContains(r, 'Open reports')
        self.assertContains(r, '>12<')
        self.assertContains(r, 'is-warn')

    def test_overview_pending_page_has_verify_form_with_csrf(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'org@example.com')
        self.assertContains(r, 'action="/dashboard/users/902/verify/"')
        self.assertContains(r, 'csrfmiddlewaretoken')

    def test_overview_empty_states(self):
        STATE.update(pending=[], reports=[])
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'No accounts waiting.')
        self.assertContains(r, 'No reports.')

    def test_subnav_links(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'href="/dashboard/users/"')
        self.assertContains(r, 'href="/dashboard/reports/"')

    def test_navbar_dashboard_link_only_for_admin(self):
        r = self.client.get(reverse('resources:list'))
        self.assertContains(r, 'href="/dashboard/"')
        self.client.force_login(self.student)
        r = self.client.get(reverse('resources:list'))
        self.assertNotContains(r, 'href="/dashboard/"')

    # ----- users -----
    def test_users_table_rows_and_badges(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, 'other@example.com')
        self.assertContains(r, 'Page / Organisation')
        self.assertContains(r, 'Unverified')

    def test_users_search_keeps_value_and_filters(self):
        r = self.client.get(reverse('dashboard:users'), {'search': 'org'})
        self.assertContains(r, 'value="org"')
        self.assertContains(r, 'org@example.com')
        self.assertNotContains(r, 'other@example.com')

    def test_users_empty_state(self):
        r = self.client.get(reverse('dashboard:users'), {'search': 'nobody'})
        self.assertContains(r, 'No users match your filters.')

    def test_no_toggle_button_for_own_account(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertNotContains(r, f'/dashboard/users/{self.admin.id}/toggle/')
        self.assertContains(r, '/dashboard/users/901/toggle/')

    def test_verify_only_for_unverified_page_accounts(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, '/dashboard/users/902/verify/')
        self.assertNotContains(r, '/dashboard/users/901/verify/')
        self.org.is_verified = True
        r = self.client.get(reverse('dashboard:users'))
        self.assertNotContains(r, '/dashboard/users/902/verify/')

    def test_user_action_forms_are_post_with_csrf(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, 'method="post"')
        self.assertContains(r, 'csrfmiddlewaretoken')
        self.assertContains(r, 'data-confirm')

    # ----- reports -----
    def test_reports_render_with_actions(self):
        r = self.client.get(reverse('dashboard:reports'))
        self.assertContains(r, 'Camera')
        self.assertContains(r, 'Scam or fraud')
        self.assertContains(r, 'reporter@example.com')
        self.assertContains(r, 'action="/dashboard/reports/7/hide/"')
        self.assertContains(r, 'action="/dashboard/reports/7/dismiss/"')
        self.assertContains(r, 'csrfmiddlewaretoken')

    def test_hidden_listing_has_no_hide_button(self):
        STATE['reports'] = [fake_report(7, hidden=True)]
        r = self.client.get(reverse('dashboard:reports'))
        self.assertContains(r, 'already hidden')
        self.assertNotContains(r, '/dashboard/reports/7/hide/')

    def test_reports_escape_html(self):
        STATE['reports'] = [fake_report(7, details='<script>alert(1)</script>')]
        r = self.client.get(reverse('dashboard:reports'))
        self.assertNotContains(r, '<script>alert(1)</script>')
        self.assertContains(r, '&lt;script&gt;')

    def test_reports_empty_state(self):
        STATE['reports'] = []
        r = self.client.get(reverse('dashboard:reports'))
        self.assertContains(r, 'No open reports.')