from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountTests(TestCase):
    def test_signup_hashes_password_and_logs_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "carol",
                "email": "Carol@Example.com",
                "password1": "Str0ng-pass-123",
                "password2": "Str0ng-pass-123",
            },
        )
        self.assertRedirects(response, reverse("gallery:my-items"))
        user = User.objects.get(username="carol")
        self.assertEqual(user.email, "carol@example.com")
        self.assertNotEqual(user.password, "Str0ng-pass-123")
        self.assertTrue(user.check_password("Str0ng-pass-123"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_rejected(self):
        User.objects.create_user("dave", "dave@example.com", "Str0ng-pass-123")
        response = self.client.post(
            reverse("signup"),
            {
                "username": "dave2",
                "email": "DAVE@example.com",
                "password1": "Str0ng-pass-123",
                "password2": "Str0ng-pass-123",
            },
        )
        self.assertContains(response, "already exists")

    def test_weak_password_rejected(self):
        response = self.client.post(
            reverse("signup"),
            {"username": "erin", "email": "erin@example.com", "password1": "12345678", "password2": "12345678"},
        )
        self.assertFalse(User.objects.filter(username="erin").exists())
        self.assertEqual(response.status_code, 200)

    def test_profile_requires_login_and_updates(self):
        self.assertEqual(self.client.get(reverse("profile")).status_code, 302)
        user = User.objects.create_user("frank", "frank@example.com", "Str0ng-pass-123")
        self.client.force_login(user)
        response = self.client.post(
            reverse("profile"), {"first_name": "Frank", "last_name": "M", "email": "frank@example.com"}
        )
        self.assertRedirects(response, reverse("profile"))
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Frank")

    def test_login_and_logout(self):
        User.objects.create_user("gina", "gina@example.com", "Str0ng-pass-123")
        response = self.client.post(reverse("login"), {"username": "gina", "password": "Str0ng-pass-123"})
        self.assertRedirects(response, reverse("gallery:my-items"))
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("gallery:list"))
