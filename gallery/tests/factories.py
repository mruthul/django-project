import io

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image as PILImage

from gallery.models import Item

User = get_user_model()


def make_image(name="photo.png", size=(20, 20), fmt="PNG"):
    buffer = io.BytesIO()
    PILImage.new("RGB", size, "#336699").save(buffer, fmt)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type=f"image/{fmt.lower()}")


def make_user(username="alice", password="Str0ng-pass-123"):
    return User.objects.create_user(username, f"{username}@example.com", password)


def make_item(owner, **kwargs):
    data = {"name": "Model S", "brand": "Tesla", "year": 2022, "image": make_image()}
    data.update(kwargs)
    return Item.objects.create(owner=owner, **data)
