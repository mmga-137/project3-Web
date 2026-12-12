from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import BlogPost


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model()
        cls.author = users.objects.create_user(username="alice")
        cls.reader = users.objects.create_user(username="bob")
        cls.admin = users.objects.create_superuser(username="editor")
        cls.post = BlogPost.objects.create(owner=cls.author, title="First entry", text="Original.")

    def setUp(self):
        self.home = reverse("blogs:home")
        self.new = reverse("blogs:new_post")
        self.edit = reverse("blogs:edit_post", args=[self.post.pk])

    def test_public_home_orders_by_date_then_id(self):
        older = BlogPost.objects.create(owner=self.reader, title="Earlier entry", text="Earlier.")
        tied = BlogPost.objects.create(owner=self.reader, title="Tied entry", text="Same date.")
        BlogPost.objects.filter(pk=older.pk).update(date_added=self.post.date_added - timedelta(days=1))
        BlogPost.objects.filter(pk=tied.pk).update(date_added=self.post.date_added)
        response = self.client.get(self.home)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["posts"]), [older, self.post, tied])
        self.assertNotContains(response, self.edit)

    def test_guest_cannot_create_or_edit(self):
        for address in (self.new, self.edit):
            for request in (self.client.get, self.client.post):
                with self.subTest(address=address, method=request.__name__):
                    target = reverse("login") + f"?next={address}"
                    self.assertRedirects(request(address), target)
        self.assertEqual(BlogPost.objects.count(), 1)
        self.post.refresh_from_db()
        self.assertEqual(self.post.text, "Original.")

    def test_signup_and_post_only_logout(self):
        password = "G4rden!LeafDesk31"
        response = self.client.post(reverse("signup"), {
            "username": "new_writer", "password1": password, "password2": password,
        })
        self.assertRedirects(response, self.home)
        self.assertEqual(self.client.get(self.new).status_code, 200)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("logout")), self.home)
        self.assertTrue(self.client.login(username="new_writer", password=password))

    def test_new_post_assigns_current_author(self):
        self.client.force_login(self.reader)
        response = self.client.post(self.new, {
            "title": "New entry", "text": "Two lines.\nSecond line.", "owner": self.author.pk,
        })
        self.assertRedirects(response, self.home)
        self.assertEqual(BlogPost.objects.get(title="New entry").owner, self.reader)

    def test_blank_title_is_rejected(self):
        self.client.force_login(self.author)
        response = self.client.post(self.new, {"title": " ", "text": "Body."})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].errors.as_data()["title"][0].code, "required")
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_owner_can_edit_without_changing_ownership_or_date(self):
        self.client.force_login(self.author)
        original_date = self.post.date_added
        self.assertContains(self.client.get(self.home), self.edit)
        self.assertEqual(self.client.get(self.edit).context["form"].instance, self.post)
        response = self.client.post(self.edit, {
            "title": "Revised", "text": "Edited.", "owner": self.reader.pk,
        })
        self.assertRedirects(response, self.home)
        self.post.refresh_from_db()
        self.assertEqual((self.post.title, self.post.text), ("Revised", "Edited."))
        self.assertEqual(self.post.owner, self.author)
        self.assertEqual(self.post.date_added, original_date)

    def test_other_user_cannot_open_or_submit_edit_form(self):
        self.client.force_login(self.reader)
        self.assertNotContains(self.client.get(self.home), self.edit)
        self.assertContains(self.client.get(self.edit), "无权编辑", status_code=403)
        response = self.client.post(self.edit, {"title": "Changed", "text": "Changed."})
        self.assertEqual(response.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual((self.post.title, self.post.text), ("First entry", "Original."))

    def test_unknown_post_returns_404(self):
        self.client.force_login(self.author)
        self.assertEqual(self.client.get(reverse("blogs:edit_post", args=[9999])).status_code, 404)

    def test_post_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.author)
        response = client.post(self.new, {"title": "CSRF test", "text": "Missing token."})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_admin_posts_belong_to_signed_in_admin(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("admin:blogs_blogpost_add"), {
            "title": "Admin entry", "text": "Posted through admin.", "_save": "Save",
        })
        self.assertRedirects(response, reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(BlogPost.objects.get(title="Admin entry").owner, self.admin)
        self.assertNotContains(self.client.get(reverse("admin:blogs_blogpost_changelist")), self.post.title)
