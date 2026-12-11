import io

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from gallery.models import Item

DEMO_ITEMS = [
    ("City Hatchback", "Suzuki", 2021, "#1f6feb"),
    ("Family SUV", "Toyota", 2023, "#2da44e"),
    ("Sports Coupe", "Porsche", 2022, "#cf222e"),
    ("Electric Sedan", "Tesla", 2024, "#8250df"),
    ("Pickup Truck", "Ford", 2020, "#bf8700"),
    ("Compact Crossover", "Hyundai", 2022, "#0a7ea4"),
    ("Classic Roadster", "Mazda", 2019, "#d1242f"),
    ("Luxury Saloon", "BMW", 2024, "#24292f"),
]


def placeholder_image(title, colour):
    image = Image.new("RGB", (800, 600), colour)
    draw = ImageDraw.Draw(image)
    draw.text((40, 520), title, fill="white", font_size=48)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=85)
    return ContentFile(buffer.getvalue(), name="demo.jpg")


class Command(BaseCommand):
    help = "Create a demo user (demo / demo-pass-123) and sample gallery items."

    def handle(self, *args, **options):
        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(username="demo", defaults={"email": "demo@example.com"})
        if created:
            user.set_password("demo-pass-123")  # noqa: S106 - documented demo credentials
            user.save()
        added = 0
        for name, brand, year, colour in DEMO_ITEMS:
            if Item.objects.filter(owner=user, name=name).exists():
                continue
            Item.objects.create(
                owner=user,
                name=name,
                brand=brand,
                year=year,
                description=f"Demo entry for the {brand} {name.lower()}.",
                image=placeholder_image(f"{brand} {name}", colour),
            )
            added += 1
        self.stdout.write(self.style.SUCCESS(f"Demo user ready (demo / demo-pass-123); {added} items added."))
