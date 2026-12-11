from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from gallery.models import Item

from .base import MediaTestCase
from .factories import make_image, make_item, make_user


class ItemApiTests(MediaTestCase):
    def setUp(self):
        self.api = APIClient()
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.item = make_item(self.alice, name="Civic", brand="Honda", year=2020)
        make_item(self.alice, name="Hidden", is_published=False)
        self.list_url = reverse("item-list")

    def test_anonymous_can_list_published_only(self):
        response = self.api.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        names = [row["name"] for row in response.data["results"]]
        self.assertEqual(names, ["Civic"])

    def test_filter_by_brand(self):
        make_item(self.bob, name="Corolla", brand="Toyota", year=2018)
        response = self.api.get(self.list_url, {"brand": "Toyota"})
        self.assertEqual([r["name"] for r in response.data["results"]], ["Corolla"])

    def test_anonymous_cannot_create(self):
        response = self.api.post(self.list_url, {"name": "X"})
        self.assertEqual(response.status_code, 401)

    def test_token_auth_and_create(self):
        response = self.api.post(reverse("api-token"), {"username": "bob", "password": "Str0ng-pass-123"})
        self.assertEqual(response.status_code, 200)
        self.api.credentials(HTTP_AUTHORIZATION=f"Token {response.data['token']}")
        response = self.api.post(
            self.list_url,
            {"name": "Swift", "brand": "Suzuki", "year": 2021, "image": make_image()},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["owner"], "bob")

    def test_only_owner_can_update_or_delete(self):
        url = reverse("item-detail", args=[self.item.pk])
        token = Token.objects.create(user=self.bob)
        self.api.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(self.api.patch(url, {"name": "Hacked"}).status_code, 403)
        self.assertEqual(self.api.delete(url).status_code, 403)

        self.api.force_authenticate(self.alice)
        self.assertEqual(self.api.patch(url, {"name": "Civic Type R"}).status_code, 200)
        self.assertEqual(self.api.delete(url).status_code, 204)
        self.assertFalse(Item.objects.filter(pk=self.item.pk).exists())
