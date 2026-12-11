from django.urls import reverse

from gallery.models import Item

from .base import MediaTestCase
from .factories import make_image, make_item, make_user


class GalleryViewTests(MediaTestCase):
    def setUp(self):
        self.alice = make_user("alice")
        self.bob = make_user("bob")
        self.published = make_item(self.alice, name="Civic", brand="Honda", year=2020)
        self.draft = make_item(self.alice, name="Secret", is_published=False)

    def test_public_list_shows_only_published(self):
        response = self.client.get(reverse("gallery:list"))
        self.assertContains(response, "Civic")
        self.assertNotContains(response, "Secret")

    def test_search_and_filters(self):
        make_item(self.bob, name="Corolla", brand="Toyota", year=2018)
        response = self.client.get(reverse("gallery:list"), {"brand": "toyota"})
        self.assertContains(response, "Corolla")
        self.assertNotContains(response, "Civic")
        response = self.client.get(reverse("gallery:list"), {"q": "civ", "year": 2020})
        self.assertContains(response, "Civic")

    def test_draft_visible_to_owner_only(self):
        url = self.draft.get_absolute_url()
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.alice)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_create_requires_login(self):
        response = self.client.get(reverse("gallery:create"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('gallery:create')}")

    def test_create_sets_owner(self):
        self.client.force_login(self.bob)
        response = self.client.post(
            reverse("gallery:create"),
            {"name": "Swift", "brand": "Suzuki", "year": 2021, "image": make_image(), "is_published": "on"},
        )
        item = Item.objects.get(name="Swift")
        self.assertEqual(item.owner, self.bob)
        self.assertRedirects(response, item.get_absolute_url())

    def test_non_owner_cannot_edit_or_delete(self):
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(reverse("gallery:update", args=[self.published.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("gallery:delete", args=[self.published.pk])).status_code, 403)
        self.assertTrue(Item.objects.filter(pk=self.published.pk).exists())

    def test_owner_can_delete(self):
        self.client.force_login(self.alice)
        response = self.client.post(reverse("gallery:delete", args=[self.published.pk]))
        self.assertRedirects(response, reverse("gallery:my-items"))
        self.assertFalse(Item.objects.filter(pk=self.published.pk).exists())
