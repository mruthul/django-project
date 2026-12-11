import uuid
from pathlib import Path

from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse

from .validators import validate_image_size, validate_year


def item_image_path(instance, filename):
    """Store uploads under a random name so user file names never reach the disk."""
    ext = Path(filename).suffix.lower()
    return f"items/{instance.owner_id}/{uuid.uuid4().hex}{ext}"


class Item(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=120)
    brand = models.CharField(max_length=80, db_index=True)
    year = models.PositiveSmallIntegerField(validators=[validate_year], db_index=True)
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to=item_image_path,
        validators=[
            FileExtensionValidator(["jpg", "jpeg", "png", "webp"]),
            validate_image_size,
        ],
    )
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["brand", "year"])]

    def __str__(self):
        return f"{self.name} ({self.brand}, {self.year})"

    def get_absolute_url(self):
        return reverse("gallery:detail", args=[self.pk])
