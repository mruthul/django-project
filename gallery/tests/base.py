import shutil
import tempfile

from django.test import TestCase, override_settings

MEDIA = tempfile.mkdtemp(prefix="showcase-test-media-")


@override_settings(MEDIA_ROOT=MEDIA)
class MediaTestCase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)
