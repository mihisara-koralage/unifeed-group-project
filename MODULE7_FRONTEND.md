# Module 7: Admin dashboard frontend handoff

Frontend for the admin dashboard: overview stats, user management and
reported-listing moderation, in the existing UniFeed theme.
**Integration is pending.** No models, migrations or permissions are added by
this change. The navbar Dashboard link shows only to admins once
`dashboard:overview` exists.

## Routes (namespace `dashboard`)

| Name             | Path                                | Notes                         |
|------------------|-------------------------------------|-------------------------------|
| `overview`       | `/dashboard/`                       | GET                           |
| `users`          | `/dashboard/users/`                 | GET: `search`, `role`, `page` |
| `user_verify`    | `/dashboard/users/<id>/verify/`     | POST only, CSRF               |
| `user_toggle`    | `/dashboard/users/<id>/toggle/`     | POST only, CSRF               |
| `reports`        | `/dashboard/reports/`               | GET                           |
| `report_dismiss` | `/dashboard/reports/<id>/dismiss/`  | POST only, CSRF               |
| `report_hide`    | `/dashboard/reports/<id>/hide/`     | POST only, hides the listing  |

## Context

- overview: `stats` (keys `users, students, pages, posts, events, listings,
  resources, open_reports`), `pending_pages` (unverified Page users),
  `recent_reports`
- users: `users`, `search`, `active_role`, `roles` (choices), optional `page_obj`
- reports: `reports`; each has `id, listing (id, title, is_approved), reporter,
  reason (get_reason_display), details, created_at`

## Requests to the backend owner

1. Every view must enforce admin-only access. Template flags only hide controls.
2. All action views are `@require_POST`.
3. An admin must not be able to deactivate their own account.
4. Paginate the users list (for example 25 per page) and pass `page_obj`.
5. The marketplace listing link uses `marketplace:detail` if it exists.

## Verify

```
python manage.py check
python manage.py test dashboard --settings=config.test_settings
```
Tests use fixture routes and fake data. They do not test persistence or real permissions.