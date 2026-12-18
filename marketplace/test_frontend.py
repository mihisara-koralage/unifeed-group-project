from decimal import Decimal
from types import SimpleNamespace

from django import forms
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.test import TestCase, override_settings
from django.urls import include, path, reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

User = get_user_model()

CATEGORIES = [('books', 'Books & Notes'), ('electronics', 'Electronics'), ('other', 'Other')]
CONDITIONS = [('new', 'New'), ('good', 'Good')]
REASONS = [('scam', 'Scam or fraud'), ('other', 'Other')]

# Shared test state, reset in setUp
STATE = {'listings': [], 'already_reported': False, 'per_page': 12}


# ---------- fake data ----------
class FakeImages:
    def __init__(self, urls):
        self._items = [SimpleNamespace(image=SimpleNamespace(url=u)) for u in urls]

    def all(self):
        return self._items


class FakeListing:
    def __init__(self, pk, seller, title='Camera', description='Works well',
                 price='45000.00', category='electronics', condition='good',
                 location='Library gate', contact_info='0771234567',
                 is_active=True, image_urls=()):
        self.id = pk
        self.pk = pk
        self.seller = seller
        self.title = title
        self.description = description
        self.price = Decimal(price)
        self.category = category
        self.condition = condition
        self.location = location
        self.contact_info = contact_info
        self.is_active = is_active
        self.created_at = timezone.now()
        self.images = FakeImages(image_urls)

    @property
    def primary_image(self):
        items = self.images.all()
        return items[0] if items else None

    def get_category_display(self):
        return dict(CATEGORIES).get(self.category, self.category)

    def get_condition_display(self):
        return dict(CONDITIONS).get(self.condition, self.condition)


# ---------- fixture forms (names match the real backend forms) ----------
class FixtureListingForm(forms.Form):
    title = forms.CharField(max_length=200)
    description = forms.CharField(widget=forms.Textarea)
    price = forms.DecimalField(max_digits=8, decimal_places=2)
    category = forms.ChoiceField(choices=CATEGORIES)
    condition = forms.ChoiceField(choices=CONDITIONS)
    location = forms.CharField(max_length=200)
    contact_info = forms.CharField(max_length=200)
    image_1 = forms.ImageField(required=False)
    image_2 = forms.ImageField(required=False)
    image_3 = forms.ImageField(required=False)


class FixtureReportForm(forms.Form):
    reason = forms.ChoiceField(choices=REASONS)
    details = forms.CharField(required=False, widget=forms.Textarea)


# ---------- fixture views ----------
def browse(request):
    items = list(STATE['listings'])
    category = request.GET.get('category', '')
    search = request.GET.get('search', '').strip()
    if category:
        items = [l for l in items if l.category == category]
    if search:
        items = [l for l in items if search.lower() in l.title.lower()]
    page_obj = Paginator(items, STATE['per_page']).get_page(request.GET.get('page'))
    return render(request, 'marketplace/browse.html', {
        'listings': page_obj, 'page_obj': page_obj, 'categories': CATEGORIES,
        'active_cat': category, 'search': search,
    })


def detail(request, listing_id):
    listing = next(l for l in STATE['listings'] if l.id == listing_id)
    return render(request, 'marketplace/detail.html', {
        'listing': listing, 'already_reported': STATE['already_reported'],
    })


def create(request):
    if request.method == 'POST':
        form = FixtureListingForm(request.POST, request.FILES)
        if form.is_valid():
            return redirect('marketplace:browse')
    else:
        form = FixtureListingForm()
    return render(request, 'marketplace/create.html', {'form': form})


@require_POST
def sold(request, listing_id):
    return redirect('marketplace:browse')


def report(request, listing_id):
    listing = next(l for l in STATE['listings'] if l.id == listing_id)
    form = FixtureReportForm()
    return render(request, 'marketplace/report.html', {'form': form, 'listing': listing})


marketplace_patterns = [
    path('', browse, name='browse'),
    path('sell/', create, name='create'),
    path('<int:listing_id>/', detail, name='detail'),
    path('<int:listing_id>/sold/', sold, name='sold'),
    path('<int:listing_id>/report/', report, name='report'),
]

# Used only by these tests (see override_settings below)
urlpatterns = [
    path('users/', include('users.urls')),
    path('', include('feed.urls')),
    path('messages/', include('messaging.urls')),
    path('resources/', include('resources.urls')),
    path('marketplace/', include((marketplace_patterns, 'marketplace'))),
]


def make_user(email, role):
    user = User(email=email)
    if hasattr(user, 'role'):
        user.role = role
    user.set_password('pass12345')
    user.save()
    if not hasattr(user, 'role') and hasattr(user, 'profile') and hasattr(user.profile, 'role'):
        user.profile.role = role
        user.profile.save()
    return user


@override_settings(ROOT_URLCONF='marketplace.test_frontend')
class MarketplaceFrontendTests(TestCase):
    def setUp(self):
        self.seller = make_user('seller@example.com', 'student')
        self.buyer = make_user('buyer@example.com', 'student')
        self.org = make_user('org@example.com', 'page')
        self.listing = FakeListing(1, self.seller, image_urls=['/media/a.jpg', '/media/b.jpg'])
        STATE.update(listings=[self.listing], already_reported=False, per_page=12)

    # ----- browse -----
    def test_browse_shows_card_and_link(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'))
        self.assertContains(r, 'Camera')
        self.assertContains(r, 'LKR 45')
        self.assertContains(r, 'href="/marketplace/1/"')

    def test_browse_escapes_html(self):
        STATE['listings'] = [FakeListing(1, self.seller, title='<script>alert(1)</script>')]
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'))
        self.assertNotContains(r, '<script>alert(1)</script>')
        self.assertContains(r, '&lt;script&gt;')

    def test_browse_empty_state(self):
        STATE['listings'] = []
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'))
        self.assertContains(r, 'Nothing for sale yet.')
        self.assertContains(r, 'Sell the first item')

    def test_browse_keeps_search_and_category(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'), {'category': 'books', 'search': 'lamp'})
        self.assertContains(r, 'value="lamp"')
        self.assertContains(r, 'name="category" value="books"')
        self.assertContains(r, 'No listings match your filters.')

    def test_browse_sell_button_only_for_students(self):
        sell_url = reverse('marketplace:create')
        self.client.force_login(self.buyer)
        self.assertContains(self.client.get(reverse('marketplace:browse')), sell_url)
        self.client.force_login(self.org)
        self.assertNotContains(self.client.get(reverse('marketplace:browse')), sell_url)

    def test_browse_sold_badge(self):
        self.listing.is_active = False
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'))
        self.assertContains(r, 'mp-sold')

    def test_browse_pagination_links(self):
        STATE['listings'] = [FakeListing(1, self.seller), FakeListing(2, self.seller, title='Lamp')]
        STATE['per_page'] = 1
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'))
        self.assertContains(r, 'Page 1 of 2')
        self.assertContains(r, 'href="?page=2"')

    def test_navbar_has_marketplace_link(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:browse'))
        self.assertContains(r, 'href="/marketplace/"')

    # ----- detail -----
    def test_owner_sees_sold_form_with_csrf_and_no_message_button(self):
        self.client.force_login(self.seller)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'action="/marketplace/1/sold/"')
        self.assertContains(r, 'method="post"')
        self.assertContains(r, 'csrfmiddlewaretoken')
        self.assertContains(r, 'Mark as sold')
        self.assertNotContains(r, 'Message seller')
        self.assertNotContains(r, 'Report listing')

    def test_buyer_sees_message_and_report_not_sold_button(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'Message seller')
        self.assertContains(r, reverse('messaging:conversation', args=[self.seller.id]))
        self.assertContains(r, 'Report listing')
        self.assertNotContains(r, 'Mark as sold')

    def test_page_account_cannot_message_seller(self):
        self.client.force_login(self.org)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertNotContains(r, 'Message seller')

    def test_sold_listing_hides_contact_and_message(self):
        self.listing.is_active = False
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'has been sold')
        self.assertNotContains(r, '0771234567')
        self.assertNotContains(r, 'Message seller')

    def test_active_listing_shows_contact(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, '0771234567')

    def test_already_reported_hides_report_link(self):
        STATE['already_reported'] = True
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'already reported')
        self.assertNotContains(r, 'Report listing')

    def test_gallery_thumbnails_only_with_multiple_photos(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'data-gallery-thumb', count=2)
        STATE['listings'] = [FakeListing(1, self.seller, image_urls=['/media/a.jpg'])]
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertNotContains(r, 'data-gallery-thumb')

    def test_detail_without_photos(self):
        STATE['listings'] = [FakeListing(1, self.seller)]
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'No photos')

    def test_detail_shows_safety_notice(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:detail', args=[1]))
        self.assertContains(r, 'Safety reminder')

    # ----- create -----
    def test_create_form_markup(self):
        self.client.force_login(self.seller)
        r = self.client.get(reverse('marketplace:create'))
        self.assertContains(r, 'multipart/form-data')
        self.assertContains(r, 'csrfmiddlewaretoken')
        self.assertContains(r, 'type="file"', count=3)

    def test_create_shows_field_errors(self):
        self.client.force_login(self.seller)
        r = self.client.post(reverse('marketplace:create'), {})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'This field is required.')

    # ----- report -----
    def test_report_form_renders(self):
        self.client.force_login(self.buyer)
        r = self.client.get(reverse('marketplace:report', args=[1]))
        self.assertContains(r, 'Report listing')
        self.assertContains(r, 'Scam or fraud')
        self.assertContains(r, 'csrfmiddlewaretoken')