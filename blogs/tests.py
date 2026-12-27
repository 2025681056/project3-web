"""Automated acceptance checks for every item in 项目三- Web开发-个人博客作业要求.pptx.

Run with: python manage.py test blogs
The four rows of the slide-4 access table are covered explicitly, along with
the homepage, the two forms, persistence and the 302/403/200 response codes
described in 项目三- Web开发-Django.pptx.
"""
from datetime import timedelta

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.template.defaultfilters import date as date_filter
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

PASSWORD = 'project3-demo-pass-123'


def make_post(owner, title, text, days_ago=0):
    post = BlogPost.objects.create(owner=owner, title=title, text=text)
    if days_ago:
        BlogPost.objects.filter(pk=post.pk).update(
            date_added=timezone.now() - timedelta(days=days_ago)
        )
        post.refresh_from_db()
    return post


class BlogAcceptanceTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.mina = User.objects.create_user(username='mina', password=PASSWORD)
        self.kai = User.objects.create_user(username='kai', password=PASSWORD)
        self.client = Client()
        self.older = make_post(
            self.mina, 'An evening at the west gate', 'The old body text.', days_ago=4
        )
        self.newer = make_post(
            self.mina, 'The lakeside loop', 'Start at the library.', days_ago=0
        )

    def login_as(self, username):
        self.assertTrue(self.client.login(username=username, password=PASSWORD))

    def detail_url(self, post):
        return reverse('blogs:detail', kwargs={'pk': post.pk})

    def edit_url(self, post):
        return reverse('blogs:edit_post', kwargs={'pk': post.pk})

    # --- Slide 2: homepage -------------------------------------------------
    def test_home_introduces_author_and_lists_all_posts_by_date_for_guest(self):
        response = self.client.get(reverse('blogs:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, settings.BLOG_AUTHOR_NAME)
        self.assertContains(response, settings.BLOG_AUTHOR_BIO)
        self.assertContains(response, self.newer.title)
        self.assertContains(response, self.older.title)
        self.assertContains(response, date_filter(self.newer.date_added, 'j M Y'))
        self.assertContains(response, date_filter(self.older.date_added, 'j M Y'))
        self.assertContains(response, self.detail_url(self.newer))
        self.assertContains(response, self.detail_url(self.older))
        self.assertEqual(list(response.context['posts']), [self.newer, self.older])

    def test_home_shows_empty_message_when_no_posts(self):
        BlogPost.objects.all().delete()
        response = self.client.get(reverse('blogs:home'))
        self.assertContains(response, 'No posts yet.')

    def test_detail_is_public_for_guest(self):
        response = self.client.get(self.detail_url(self.newer))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.newer.title)
        self.assertContains(response, self.newer.text)

    def test_guest_can_still_read_after_signing_out(self):
        self.login_as('mina')
        self.client.post(reverse('logout'))
        self.assertEqual(self.client.get(reverse('blogs:home')).status_code, 200)
        response = self.client.get(self.detail_url(self.older))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.older.text)

    def test_unknown_post_returns_404(self):
        response = self.client.get(reverse('blogs:detail', kwargs={'pk': 99999}))
        self.assertEqual(response.status_code, 404)

    # --- Slide 4, row 2: guest cannot add or edit -------------------------
    def test_guest_new_post_redirects_to_login(self):
        url = reverse('blogs:new_post')
        response = self.client.get(url)
        self.assertRedirects(
            response, '/accounts/login/?next=' + url, fetch_redirect_response=False
        )
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_guest_edit_post_redirects_to_login(self):
        url = self.edit_url(self.newer)
        response = self.client.get(url)
        self.assertRedirects(
            response, '/accounts/login/?next=' + url, fetch_redirect_response=False
        )
        response = self.client.post(url, {'title': 'Hacked', 'text': 'Hacked'})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login/'))
        self.newer.refresh_from_db()
        self.assertEqual(self.newer.title, 'The lakeside loop')

    def test_login_page_renders_and_login_works(self):
        response = self.client.get('/accounts/login/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign in')
        response = self.client.post(
            '/accounts/login/?next=' + reverse('blogs:new_post'),
            {'username': 'mina', 'password': PASSWORD},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('blogs:new_post'))

    # --- Slide 3: BlogPost model, two forms and persistence ---------------
    def test_blogpost_has_required_fields_and_owner_link(self):
        fields = {f.name for f in BlogPost._meta.get_fields()}
        self.assertTrue({'title', 'text', 'date_added', 'owner'}.issubset(fields))
        self.assertEqual(BlogPost._meta.get_field('owner').remote_field.model,
                         get_user_model())
        self.assertIn(BlogPost, admin.site._registry)

    def test_owner_publishes_post_with_owner_set_from_request_user(self):
        self.login_as('mina')
        response = self.client.get(reverse('blogs:new_post'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.newer.title)
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:new_post'),
            {'title': 'A third post', 'text': 'Body of the third post.'},
        )
        self.assertEqual(BlogPost.objects.count(), before + 1)
        post = BlogPost.objects.get(title='A third post')
        self.assertEqual(post.owner, self.mina)
        self.assertRedirects(response, self.detail_url(post),
                             fetch_redirect_response=False)
        self.assertContains(self.client.get(self.detail_url(post)), 'A third post')
        self.assertContains(self.client.get(reverse('blogs:home')), 'A third post')

    def test_new_post_rejects_blank_title(self):
        self.login_as('mina')
        before = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:new_post'), {'title': '', 'text': 'Text only.'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This field is required.')
        self.assertEqual(BlogPost.objects.count(), before)

    def test_edit_form_loads_existing_title_and_text(self):
        self.login_as('mina')
        response = self.client.get(self.edit_url(self.newer))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.newer.title)
        self.assertContains(response, self.newer.text)

    def test_owner_edit_updates_the_same_post(self):
        self.login_as('mina')
        pk = self.newer.pk
        original_date = self.newer.date_added
        response = self.client.post(
            self.edit_url(self.newer),
            {'title': 'The lakeside loop at sunset', 'text': 'Updated body text.'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, self.detail_url(self.newer))
        self.newer.refresh_from_db()
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertEqual(self.newer.pk, pk)
        self.assertEqual(self.newer.title, 'The lakeside loop at sunset')
        self.assertEqual(self.newer.text, 'Updated body text.')
        self.assertEqual(self.newer.owner, self.mina)
        self.assertEqual(self.newer.date_added, original_date)
        self.assertContains(
            self.client.get(self.detail_url(self.newer)), 'The lakeside loop at sunset'
        )
        self.assertContains(
            self.client.get(reverse('blogs:home')), 'The lakeside loop at sunset'
        )

    def test_invalid_edit_keeps_original_title(self):
        self.login_as('mina')
        response = self.client.post(
            self.edit_url(self.newer), {'title': '', 'text': 'Kept input.'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This field is required.')
        self.newer.refresh_from_db()
        self.assertEqual(self.newer.title, 'The lakeside loop')
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_posts_and_owner_persist_across_fresh_requests(self):
        fresh = Client()
        self.assertEqual(fresh.get(reverse('blogs:home')).status_code, 200)
        posts = list(BlogPost.objects.order_by('-date_added', '-pk'))
        self.assertEqual(len(posts), 2)
        self.assertEqual(posts[0].owner, self.mina)
        self.assertEqual(posts[1].text, 'The old body text.')
        self.assertEqual(fresh.get(self.detail_url(posts[0])).status_code, 200)

    # --- Slide 4, row 4: a different account is refused ------------------
    def test_other_account_get_returns_403(self):
        self.login_as('kai')
        self.assertEqual(self.client.get(self.detail_url(self.newer)).status_code, 200)
        response = self.client.get(self.edit_url(self.newer))
        self.assertEqual(response.status_code, 403)

    def test_other_account_post_returns_403_without_changing_post(self):
        self.login_as('kai')
        response = self.client.post(
            self.edit_url(self.newer),
            {'title': 'The lakeside loop at sunset', 'text': 'Kai was here.'},
        )
        self.assertEqual(response.status_code, 403)
        self.newer.refresh_from_db()
        self.assertEqual(self.newer.title, 'The lakeside loop')
        self.assertEqual(self.newer.text, 'Start at the library.')
        self.assertEqual(self.newer.owner, self.mina)
        self.assertEqual(BlogPost.objects.count(), 2)

    def test_edit_link_only_visible_to_owner(self):
        guest = Client()
        self.assertNotContains(guest.get(self.detail_url(self.newer)),
                               self.edit_url(self.newer))
        self.login_as('kai')
        self.assertNotContains(self.client.get(self.detail_url(self.newer)),
                               self.edit_url(self.newer))
        self.client.logout()
        self.login_as('mina')
        self.assertContains(self.client.get(self.detail_url(self.newer)),
                            self.edit_url(self.newer))
