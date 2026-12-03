"""Render self-contained sample pages without starting a server or touching a database."""
import argparse
from datetime import timedelta
from pathlib import Path
import os
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.test_settings')

import django
django.setup()

from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.test import RequestFactory, override_settings
from django.urls import resolve
from django.utils import timezone
from events.test_frontend import PreviewEventForm, sample_event


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    output = parser.parse_args().output_dir
    output.mkdir(parents=True, exist_ok=True)
    user = get_user_model()(pk=1, email='campus@example.test', first_name='Campus', last_name='Collective', role='page')
    events = [sample_event(user), sample_event(user, pk=2, title='Small ideas. Big possibilities.',
              description='A friendly workshop to share creative ideas and meet your campus community.',
              location='Learning commons', date=timezone.now() + timedelta(days=5))]
    pages = [('/events/', 'events/list.html', 'index.html', dict(events=events, search='', active_filter='upcoming', can_create_event=True)),
             ('/events/create/', 'events/create.html', 'create.html', dict(form=PreviewEventForm()))]
    for event in events:
        pages.append((f'/events/{event.pk}/', 'events/detail.html', f'event-{event.pk}.html',
                      dict(event=event, rsvp_count=12, is_attending=False, can_rsvp=True)))
    styles = '\n'.join((ROOT / 'static/css' / n).read_text(encoding='utf-8') for n in ['users.css','community.css','events.css'])
    with override_settings(ROOT_URLCONF='events.test_frontend'):
        for url, template, filename, context in pages:
            request = RequestFactory().get(url)
            request.user = user
            request.resolver_match = resolve(url)
            html = render_to_string(template, context, request=request)
            html = re.sub(r'<link\b[^>]*>', '', html)
            html = re.sub(r'<script\b[^>]*>.*?</script>', '', html, flags=re.S)
            html = html.replace('</head>', '<style>' + styles + '</style></head>')
            html = html.replace('<main id="main-content" tabindex="-1">', '<main id="main-content" tabindex="-1"><p class="notice">Static preview with sample data. Publishing and RSVP need backend integration.</p>')
            for original, local in [('/events/create/', 'create.html'),('/events/1/', 'event-1.html'),('/events/2/', 'event-2.html'),('/events/', 'index.html')]:
                html = html.replace('href="' + original + '"', 'href="' + local + '"')
            # Disable submissions in an offline sample; do not simulate success.
            html = html.replace('<form ', '<form onsubmit="return false" ')
            (output / filename).write_text(html, encoding='utf-8')
    print(output.resolve() / 'index.html')


if __name__ == '__main__':
    main()
