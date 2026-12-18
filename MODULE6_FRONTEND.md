# Module 6: Marketplace frontend handoff

The frontend implements the browse page, listing cards, detail page with photo gallery, sell form with photo previews, report form, sold state, empty states, validation feedback and responsive styling in the existing UniFeed theme.

**Integration is pending.** At implementation time `marketplace/urls.py` and the views are not connected, and this frontend change adds no models, migrations, permissions or storage. The Marketplace navigation link appears automatically once `marketplace:browse` exists.

## Required backend contract

Include `path('marketplace/', include('marketplace.urls'))` in `config/urls.py`. Use the `marketplace` namespace with these route names:

| Name     | Expected path                | Purpose                                            |
|----------|------------------------------|----------------------------------------------------|
| `browse` | `/marketplace/`              | Render `marketplace/browse.html`                   |
| `create` | `/marketplace/sell/`         | GET, or validated multipart POST to `create.html`  |
| `detail` | `/marketplace/<id>/`         | Render `marketplace/detail.html`                   |
| `sold`   | `/marketplace/<id>/sold/`    | **POST only**, CSRF-protected, seller only         |
| `report` | `/marketplace/<id>/report/`  | GET form, POST submit                              |

The listing object must expose `id`, `title`, `description`, `price`, `category`, `condition`, `location`, `contact_info`, `seller`, `is_active`, `created_at`, `primary_image` (with `.image.url`) and `images.all`.

| Template | Context                                                        |
|----------|----------------------------------------------------------------|
| Browse   | `listings`, `categories`, `active_cat`, `search`, optional `page_obj` |
| Detail   | `listing`, `already_reported`                                  |
| Create   | Bound Django `form`; return the bound form when validation fails |
| Report   | `form`, `listing`                                              |

Browse uses `search`, `category` and optional `page` query parameters. Filter and paginate on the server and preserve `search` and `category` in context.

The create form must provide fields named `title`, `description`, `price`, `category`, `condition`, `location`, `contact_info`, `image_1`, `image_2` and `image_3`. The report form must provide `reason` and `details`.

## Requests to the backend owner

1. Add `@require_POST` to `mark_sold`. The frontend sends a POST form with CSRF, not a link.
2. Derive the seller from `request.user`, never from the form.
3. Validate image type and size server-side. The 5 MB check in the browser is only a hint.
4. Paginate browse (for example 12 per page) and pass `page_obj`.
5. Template flags only hide controls. Enforce permissions in the views: only students can sell, only the seller can mark sold, and nobody can report their own listing.
6. Hide `contact_info` for sold listings if that matches your policy. The template already does this.
7. Replace the `__import__` call in `ReportForm` with a normal `from .models import Report` at the top of `forms.py`.

## Validation

```
python manage.py check
python manage.py test marketplace --settings=config.test_settings
```

`marketplace/test_frontend.py` supplies isolated fixture routes, a fixture form and fake listing objects for template tests only. It is not included by the application. Tests cover rendering, CSRF markup on the sold form, role-controlled buttons, HTML escaping, empty states, pagination links, sold state, gallery thumbnails and form errors. They do not test persistence, upload validation or live permissions.

Once the backend exists, adapt context names if needed, run integrated permission and persistence tests, and verify desktop and mobile layouts in a browser.

## Files

- `marketplace/templates/marketplace/`: `browse.html`, `detail.html`, `create.html`, `report.html`, `_card.html`, `_field.html`
- `static/css/marketplace.css`, `static/js/marketplace.js`
- `templates/base.html`: Marketplace navigation link
- `marketplace/test_frontend.py`