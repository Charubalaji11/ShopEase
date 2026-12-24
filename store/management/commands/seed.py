from django.conf import settings
from django.core.management.base import BaseCommand
from store.models import Category, Product

DATA = [  # category, name, price, stock, rating, icon, colour, description
 ("Electronics", "Wireless Headphones", 2499, 15, 4.5, "🎧", "#dbe4ff", "Over-ear Bluetooth headphones with 30-hour battery."),
 ("Electronics", "Smart Watch", 3999, 10, 4.2, "⌚", "#d3f9d8", "Fitness tracking, heart-rate monitor and notifications."),
 ("Electronics", "Portable Speaker", 1799, 0, 4.0, "🔊", "#ffe8cc", "Compact splash-resistant speaker with deep bass."),
 ("Fashion", "Cotton T-Shirt", 499, 40, 4.1, "👕", "#c5f6fa", "Soft, breathable everyday cotton tee."),
 ("Fashion", "Running Shoes", 2199, 12, 4.6, "👟", "#ffdeeb", "Lightweight shoes with cushioned soles."),
 ("Home", "Coffee Mug", 299, 50, 4.3, "☕", "#fff3bf", "350 ml ceramic mug, microwave safe."),
 ("Home", "Desk Lamp", 899, 8, 4.4, "💡", "#e5dbff", "Adjustable LED lamp for late-night study."),
 ("Books", "Python Handbook", 449, 25, 4.8, "📘", "#d0ebff", "Beginner-friendly guide to Python programming."),
]

class Command(BaseCommand):
    help = "Add sample categories and products (safe to run again)"
    def handle(self, *args, **options):
        folder = settings.MEDIA_ROOT / "products"
        folder.mkdir(parents=True, exist_ok=True)
        for n, (cat, name, price, stock, rating, icon, colour, desc) in enumerate(DATA, 1):
            (folder / f"sample{n}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><rect width="400" height="300" fill="{colour}"/>'
                f'<text x="200" y="190" font-size="120" text-anchor="middle">{icon}</text></svg>', encoding="utf-8")
            category, _ = Category.objects.get_or_create(name=cat)
            Product.objects.get_or_create(name=name, defaults=dict(category=category, price=price,
                stock=stock, rating=rating, description=desc, image=f"products/sample{n}.svg"))
        self.stdout.write("Sample data ready.")
