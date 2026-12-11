from django.core.exceptions import ValidationError
from django.test import override_settings

from .base import MediaTestCase
from .factories import make_image, make_item, make_user


class ItemModelTests(MediaTestCase):
    def setUp(self):
        self.user = make_user()

    def test_str_and_url(self):
        item = make_item(self.user)
        self.assertEqual(str(item), "Model S (Tesla, 2022)")
        self.assertEqual(item.get_absolute_url(), f"/items/{item.pk}/")

    def test_upload_gets_random_name_in_owner_folder(self):
        item = make_item(self.user, image=make_image("My Holiday Photo.png"))
        self.assertTrue(item.image.name.startswith(f"items/{self.user.pk}/"))
        self.assertNotIn("Holiday", item.image.name)

    def test_year_out_of_range_is_invalid(self):
        item = make_item(self.user)
        item.year = 1800
        with self.assertRaises(ValidationError):
            item.full_clean()

    @override_settings(MAX_UPLOAD_SIZE=10)
    def test_image_over_size_limit_is_invalid(self):
        item = make_item(self.user)
        with self.assertRaises(ValidationError):
            item.full_clean()
