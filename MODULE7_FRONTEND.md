# Module 7: Admin dashboard frontend handoff

Frontend for the admin dashboard: overview stats, user management (role change
and Page-account verification) and a moderation queue, in the existing UniFeed
theme. It is written against `dashboard/urls.py` and `dashboard/views.py`.
The navbar Dashboard link shows only for `user.is_admin`.

## Routes used (namespace `dashboard`)

| Name              | Path                                       | Method |
|-------------------|--------------------------------------------|--------|
| `overview`        | `/dashboard/`                              | GET    |
| `users`           | `/dashboard/users/` (`role`, `search`)     | GET    |
| `change_role`     | `/dashboard/users/<id>/role/` (field `role`) | POST |
| `verify_page`     | `/dashboard/users/<id>/verify/` (toggles)  | POST   |
| `moderation`      | `/dashboard/moderation/`                   | GET    |
| `delete_post`     | `/dashboard/moderation/post/<id>/delete/`  | POST   |
| `remove_listing`  | `/dashboard/moderation/listing/<id>/remove/` | POST |
| `remove_resource` | `/dashboard/moderation/resource/<id>/remove/` | POST |

## Context

- overview: `stats` with `total_users, student_count, page_count, pending_pages,
  total_posts, total_messages, total_resources, total_events, upcoming_events,
  total_listings, open_reports`
- users: `users`, `active_role`, `search`
- moderation: `flagged_posts`, `open_reports` (each with `listing`, `reporter`,
  `details`, `get_reason_display`), `flagged_resources`

## Notes for the backend owner

1. `stats.pending_pages` is a count, so the overview links to
   `/dashboard/users/?role=page` rather than listing the accounts.
2. `open_reports` counts every report. There is no resolve or dismiss action, so
   reports stay in the queue after the listing is removed. The template shows
   "Listing already removed" when `listing.is_approved` is false.
3. The users list is not paginated. If it grows, pass `page_obj` and the
   template can add paging.
4. The frontend has no deactivate-user control because there is no matching view.
5. Admin-only access is enforced by `admin_required`. Templates only hide controls.

## Verify

```
python manage.py check
python manage.py test dashboard --settings=config.test_settings
```
Tests use fixture routes and fake data. They do not test persistence or real permissions.