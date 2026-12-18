"""Template contract tests. These fixture routes are never included in config.urls."""
from datetime import timedelta
from types import SimpleNamespace

from django import forms
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.shortcuts import render
from django.test import TestCase, override_settings
from django.urls import include, path, reverse, NoReverseMatch
from django.utils import timezone


class PreviewEventForm(forms.Form):
    title = forms.CharField(max_length=200)
    description = forms.CharField(widget=forms.Textarea)
    date = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    location = forms.CharField(max_length=200)
    banner = forms.ImageField(required=False, help_text='An optional event image.')


def sample_event(user, **changes):
    values = dict(pk=1, title='A little greener, together',
                  description='An afternoon of ideas, plants and campus connections.\nBring your curiosity.',
                  location='Faculty courtyard', date=timezone.now() + timedelta(days=3),
                  banner=None, organizer=user, is_past=False, is_attending=False)
    values.update(changes)
    return SimpleNamespace(**values)


def fixture_list(request):
    event = sample_event(request.user)
    if request.GET.get('unsafe'):
        event.title = '<script>alert(1)</script>'
        event.description = '<img src=x onerror=alert(1)>'
    return render(request, 'events/list.html', {
        'events': [] if request.GET.get('empty') else [event],
        'search': request.GET.get('search', ''), 'active_filter': request.GET.get('when', 'upcoming'),
        'can_create_event': request.user.is_page or request.user.is_admin,
    })


def fixture_detail(request, event_id):
    return render(request, 'events/detail.html', {
        'event': sample_event(request.user, pk=event_id, is_past=bool(request.GET.get('past'))),
        'rsvp_count': 12, 'is_attending': bool(request.GET.get('attending')),
        'can_rsvp': request.user.is_student,
    })


def fixture_create(request):
    form = PreviewEventForm(request.POST or None)
    if request.method == 'POST':
        form.is_valid()
    return render(request, 'events/create.html', {'form': form})


event_patterns = ([
    path('', fixture_list, name='list'),
    path('create/', fixture_create, name='create'),
    path('<int:event_id>/', fixture_detail, name='detail'),
    path('<int:event_id>/rsvp/', lambda request, event_id: HttpResponse(status=501), name='rsvp'),
], 'events')
urlpatterns = [path('events/', include(event_patterns)), path('', include('config.urls'))]


@override_settings(ROOT_URLCONF=__name__)
class EventFrontendTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(email='events@example.test')
        self.client.force_login(self.user)

    def test_list_and_detail_show_event_fields_and_shared_navigation(self):
        response = self.client.get('/events/')
        for text in ['A little greener, together', 'Faculty courtyard', '/events/1/', 'events.css', '>Events</a>']:
            self.assertContains(response, text)
        self.assertNotContains(response, 'href="/events/create/"')
        response = self.client.get('/events/1/')
        self.assertContains(response, '12 attending')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'method="post" action="/events/1/rsvp/"')
        self.assertContains(response, 'name="action" value="join"')

    def test_rsvp_cancellation_and_past_event_states(self):
        self.assertContains(self.client.get('/events/1/?attending=1'), 'Cancel my RSVP')
        self.assertContains(self.client.get('/events/1/?attending=1'), 'name="action" value="leave"')
        response = self.client.get('/events/1/?past=1')
        self.assertContains(response, 'This event has ended')
        self.assertNotContains(response, 'action="/events/1/rsvp/"')

    def test_creator_controls_follow_view_permission_context(self):
        self.user.role = 'page'
        self.user.save(update_fields=['role'])
        self.assertContains(self.client.get('/events/'), 'href="/events/create/"')
        self.assertNotContains(self.client.get('/events/1/'), 'action="/events/1/rsvp/"')

    def test_empty_and_search_states_escape_user_content(self):
        self.assertContains(self.client.get('/events/?empty=1&when=mine'), 'Your next campus plan awaits.')
        response = self.client.get('/events/?unsafe=1&search=%3Cscript%3E')
        self.assertContains(response, '&lt;script&gt;')
        self.assertNotContains(response, '<script>alert(1)</script>')
        self.assertNotContains(response, '<img src=x onerror=alert(1)>')

    def test_create_form_preserves_values_displays_errors_and_supports_banner(self):
        response = self.client.get('/events/create/')
        self.assertContains(response, 'enctype="multipart/form-data"')
        self.assertContains(response, 'type="datetime-local"')
        response = self.client.post('/events/create/', {'title': 'Keep this draft'})
        self.assertContains(response, 'value="Keep this draft"')
        self.assertContains(response, 'Please correct the fields below.')
        self.assertContains(response, 'This field is required.')

    @override_settings(ROOT_URLCONF='config.urls')
    def test_existing_pages_work_before_the_event_backend_is_connected(self):
        response = self.client.get('/resources/')
        self.assertEqual(response.status_code, 200)
                
        try:
            reverse('events:list')
        except NoReverseMatch:
            self.assertNotContains(response, '>Events</a>')
        else:
            self.assertContains(response, '>Events</a>')
        self.assertContains(response, '>Events</a>')

