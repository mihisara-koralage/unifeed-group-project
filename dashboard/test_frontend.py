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
ROLE_NAMES = {'student': 'Student', 'page': 'Page / Organisation', 'admin': 'Admin'}
STATE = {'stats': {}, 'users': [], 'posts': [], 'reports': [], 'resources': []}


class FakeUser:
    def __init__(self, pk, email, role='student', is_verified=False):
        self.id = self.pk = pk
        self.email = email
        self.role = role
        self.is_verified = is_verified
        self.date_joined = timezone.now()

    def get_role_display(self):
        return ROLE_NAMES[self.role]


def fake_post(pk, content='Hello campus', email='poster@example.com'):
    return SimpleNamespace(id=pk, content=content, created_at=timezone.now(),
                           author=SimpleNamespace(email=email))


def fake_report(pk, listing_id, title='Camera', details='Looks fake', removed=False):
    return SimpleNamespace(
        id=pk, details=details, created_at=timezone.now(),
        listing=SimpleNamespace(id=listing_id, title=title, is_approved=not removed),
        reporter=SimpleNamespace(email='reporter@example.com'),
        get_reason_display=lambda: 'Scam or fraud')


def fake_resource(pk, title='Past papers', email='sharer@example.com'):
    return SimpleNamespace(id=pk, title=title, created_at=timezone.now(),
                           contributor=SimpleNamespace(email=email),
                           get_category_display=lambda: 'Notes')


def overview(request):
    return render(request, 'dashboard/overview.html', {'stats': STATE['stats']})


def user_list(request):
    items = list(STATE['users'])
    role = request.GET.get('role', '')
    search = request.GET.get('search', '').strip()
    if role:
        items = [u for u in items if u.role == role]
    if search:
        items = [u for u in items if search.lower() in u.email.lower()]
    return render(request, 'dashboard/users.html', {
        'users': items, 'active_role': role, 'search': search})


def moderation_queue(request):
    return render(request, 'dashboard/moderation.html', {
        'flagged_posts': STATE['posts'],
        'open_reports': STATE['reports'],
        'flagged_resources': STATE['resources']})


@require_POST
def action(request, **kwargs):
    return redirect('dashboard:overview')


dashboard_patterns = [
    path('', overview, name='overview'),
    path('users/', user_list, name='users'),
    path('users/<int:user_id>/role/', action, name='change_role'),
    path('users/<int:user_id>/verify/', action, name='verify_page'),
    path('moderation/', moderation_queue, name='moderation'),
    path('moderation/post/<int:post_id>/delete/', action, name='delete_post'),
    path('moderation/listing/<int:listing_id>/remove/', action, name='remove_listing'),
    path('moderation/resource/<int:resource_id>/remove/', action, name='remove_resource'),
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
        self.other = FakeUser(901, 'other@example.com', role='student')
        self.org = FakeUser(902, 'org@example.com', role='page', is_verified=False)
        self.me = FakeUser(self.admin.id, 'admin@example.com', role='admin')
        STATE.update(
            stats={'total_users': 12, 'student_count': 9, 'page_count': 2, 'pending_pages': 1,
                   'total_posts': 40, 'total_messages': 100, 'total_resources': 5,
                   'total_events': 3, 'upcoming_events': 2, 'total_listings': 8,
                   'open_reports': 3},
            users=[self.me, self.other, self.org],
            posts=[fake_post(5)],
            reports=[fake_report(1, 7)],
            resources=[fake_resource(3)])

    # ----- overview -----
    def test_overview_shows_stats(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'Campus dashboard')
        self.assertContains(r, 'Total users')
        self.assertContains(r, '>12<')
        self.assertContains(r, 'Upcoming events')

    def test_overview_warns_when_pending_or_reports(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'is-warn')

    def test_overview_no_warning_when_nothing_pending(self):
        STATE['stats'] = dict(STATE['stats'], pending_pages=0, open_reports=0)
        r = self.client.get(reverse('dashboard:overview'))
        self.assertNotContains(r, 'is-warn')

    def test_overview_links(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'href="/dashboard/users/?role=page"')
        self.assertContains(r, 'href="/dashboard/moderation/"')

    def test_subnav_has_three_tabs(self):
        r = self.client.get(reverse('dashboard:overview'))
        self.assertContains(r, 'href="/dashboard/"')
        self.assertContains(r, 'href="/dashboard/users/"')
        self.assertContains(r, 'href="/dashboard/moderation/"')

    def test_navbar_dashboard_link_only_for_admin(self):
        r = self.client.get(reverse('resources:list'))
        self.assertContains(r, 'href="/dashboard/"')
        self.client.force_login(self.student)
        r = self.client.get(reverse('resources:list'))
        self.assertNotContains(r, 'href="/dashboard/"')

    # ----- users -----
    def test_users_rows_and_badges(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, 'other@example.com')
        self.assertContains(r, 'Page / Organisation')
        self.assertContains(r, 'Unverified')

    def test_users_search_keeps_value_and_filters(self):
        r = self.client.get(reverse('dashboard:users'), {'search': 'org'})
        self.assertContains(r, 'value="org"')
        self.assertContains(r, 'org@example.com')
        self.assertNotContains(r, 'other@example.com')

    def test_users_role_filter_chip_active(self):
        r = self.client.get(reverse('dashboard:users'), {'role': 'page'})
        self.assertContains(r, 'name="role" value="page"')
        self.assertContains(r, 'org@example.com')
        self.assertNotContains(r, 'other@example.com')

    def test_users_empty_state(self):
        r = self.client.get(reverse('dashboard:users'), {'search': 'nobody'})
        self.assertContains(r, 'No users match your filters.')

    def test_no_role_form_for_own_account(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertNotContains(r, f'/dashboard/users/{self.admin.id}/role/')
        self.assertContains(r, 'This is you')
        self.assertContains(r, '/dashboard/users/901/role/')

    def test_role_select_options_and_current_role_selected(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, 'name="role"')
        self.assertContains(r, '<option value="admin"')
        self.assertContains(r, '<option value="page" selected>')

    def test_verify_button_only_for_page_accounts(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, '/dashboard/users/902/verify/')
        self.assertNotContains(r, '/dashboard/users/901/verify/')
        self.assertContains(r, '>Verify<')
        self.org.is_verified = True
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, '>Unverify<')
        self.assertNotContains(r, '>Verify<')

    def test_user_action_forms_are_post_with_csrf_and_confirm(self):
        r = self.client.get(reverse('dashboard:users'))
        self.assertContains(r, 'method="post"')
        self.assertContains(r, 'csrfmiddlewaretoken')
        self.assertContains(r, 'data-confirm')

    # ----- moderation -----
    def test_moderation_reports_listing_and_actions(self):
        r = self.client.get(reverse('dashboard:moderation'))
        self.assertContains(r, 'Camera')
        self.assertContains(r, 'Scam or fraud')
        self.assertContains(r, 'reporter@example.com')
        self.assertContains(r, 'action="/dashboard/moderation/listing/7/remove/"')
        self.assertContains(r, 'csrfmiddlewaretoken')

    def test_removed_listing_has_no_remove_button(self):
        STATE['reports'] = [fake_report(1, 7, removed=True)]
        r = self.client.get(reverse('dashboard:moderation'))
        self.assertContains(r, 'already removed')
        self.assertNotContains(r, '/dashboard/moderation/listing/7/remove/')

    def test_moderation_posts_and_resources_have_post_forms(self):
        r = self.client.get(reverse('dashboard:moderation'))
        self.assertContains(r, 'action="/dashboard/moderation/post/5/delete/"')
        self.assertContains(r, 'action="/dashboard/moderation/resource/3/remove/"')
        self.assertContains(r, 'Past papers')
        self.assertContains(r, 'data-confirm')

    def test_moderation_escapes_html(self):
        STATE['posts'] = [fake_post(5, content='<script>alert(1)</script>')]
        STATE['reports'] = [fake_report(1, 7, details='<b>bold</b>')]
        r = self.client.get(reverse('dashboard:moderation'))
        self.assertNotContains(r, '<script>alert(1)</script>')
        self.assertContains(r, '&lt;script&gt;')
        self.assertNotContains(r, '<b>bold</b>')

    def test_moderation_empty_states(self):
        STATE.update(posts=[], reports=[], resources=[])
        r = self.client.get(reverse('dashboard:moderation'))
        self.assertContains(r, 'No reports.')
        self.assertContains(r, 'No posts.')
        self.assertContains(r, 'No resources.')