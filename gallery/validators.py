from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_image_size(image):
    limit = settings.MAX_UPLOAD_SIZE
    if image.size > limit:
        raise ValidationError(f"Image is too large. Maximum size is {limit // (1024 * 1024)} MB.")


def validate_year(value):
    current = timezone.now().year
    if value < 1900 or value > current + 1:
        raise ValidationError(f"Year must be between 1900 and {current + 1}.")
