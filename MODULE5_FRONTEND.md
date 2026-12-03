# Module 5 — Events frontend handoff

The frontend implements listing, event cards, detail and creation templates,
RSVP / cancellation form states, search / date filters, empty states, validation
feedback and responsive styling in the existing UniFeed theme.

**Integration is pending.** At implementation time `events/models.py`,
`views.py`, `forms.py` and the event URL patterns are placeholders locally and
on the checked GitHub branches. No event model, migration, permissions, storage
or RSVP endpoint is added by this frontend change. No sample events are written
to the real database. The navigation link appears once `events:list` exists.

## Required backend contract

Include `path('events/', include('events.urls'))` in `config/urls.py` once the
backend is ready. Use the `events` namespace with these route names:

| Name | Expected path | Purpose |
| --- | --- | --- |
| `list` | `/events/` | Render `events/list.html` |
| `detail` | `/events/<event_id>/` | Render `events/detail.html` |
| `create` | `/events/create/` | GET / validated POST to `events/create.html` |
| `rsvp` | `/events/<event_id>/rsvp/` | CSRF-protected POST, then redirect to detail |

The event object must expose `pk`, `title`, `description`, `date` (a timezone-aware
datetime), `location`, `organizer` (a user), optional `banner` (an ImageField-like
object with `.url`), and `is_past`. List items may expose `is_attending` as a
per-request annotation/property. Avoid storing per-viewer state on the event.

| Template | Additional context |
| --- | --- |
| List | `events`, `can_create_event`, `search`, `active_filter`, optional Django `page_obj` |
| Detail | `event`, `rsvp_count`, `is_attending`, `can_rsvp` |
| Create | Bound Django `form`; return the bound form when validation fails |

List queries use `search`, `when=upcoming\|mine\|past`, and optional `page`.
Filter and paginate on the server; preserve search and filter values in context.
The creation template renders the form's visible fields, so field names can be
adapted by the backend. Supply a datetime-local widget for the event datetime.
The form uses multipart POST for a banner. Validate future dates, uploads and
required text server-side; derive the organiser from the signed-in account.

RSVP forms submit `action=join` or `action=leave`. The endpoint must enforce
authentication, role rules, CSRF, event availability and one RSVP per attendee.
Joining or leaving twice must not create duplicates or negative counts. Past
events must reject RSVP changes. Use server-side messages for success/errors.
Template flags hide controls but do not provide access control. Agree the role
policy with the backend owner; fixture tests illustrate Page/Admin creation and
Student RSVP without implementing those permissions in production.

## Validation

```powershell
venv\Scripts\python.exe manage.py test --settings=config.test_settings
```

`events/test_frontend.py` supplies isolated fixture routes and an example form
for template tests only; it is not included by the application. Tests cover
rendering, POST/CSRF markup, RSVP states, role-controlled controls, escaping,
form errors and compatibility with existing pages before backend integration.
They do not test persistence, upload validation or live RSVP behaviour.

Once the backend exists, adapt these context names if needed, run integrated
permission/persistence tests, and verify desktop/mobile layouts in a browser.

## Offline visual preview

```powershell
venv\Scripts\python.exe testing\render_events_preview.py --output-dir testing\previews\events
```

Open `testing/previews/events/index.html` to review the listing, two sample
detail pages and creation form. Styles are embedded; no server or database is
required. The preview explicitly uses sample data and disables submissions.
Search filters, uploads, publishing and RSVP cannot work in the offline preview.
