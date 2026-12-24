from django.core.management import call_command
from django.test import TestCase, override_settings
from pathlib import Path
import tempfile
from .models import Product, Order, User

@override_settings(MEDIA_ROOT=Path(tempfile.mkdtemp()))
class ShopTests(TestCase):
    def setUp(self):
        call_command("seed", verbosity=0)
        self.p = Product.objects.get(name="Coffee Mug")

    def act(self, action):
        return self.client.post(f"/cart/{self.p.pk}/", {"action": action}, follow=True)

    def test_listing(self):
        r = self.client.get("/?q=mug")
        self.assertContains(r, "Coffee Mug")
        self.assertNotContains(r, "Smart Watch")
        prices = [p.price for p in self.client.get("/?sort=high").context["page"]]
        self.assertEqual(prices, sorted(prices, reverse=True))
        self.assertContains(self.client.get(f"/product/{self.p.pk}/"), "In stock")

    def test_cart(self):
        self.act("add"); self.act("increase")
        self.assertContains(self.act("decrease"), "Total: ₹299")
        self.assertContains(self.act("remove"), "cart is empty")

    def test_full_order_flow(self):
        self.assertRedirects(self.client.get("/checkout/"), "/login/?next=/checkout/")
        self.act("add")
        self.client.post("/register/", {"first_name": "Asha", "email": "Asha@example.com",
            "password1": "Str0ng!Pass99", "password2": "Str0ng!Pass99"})
        self.client.post("/logout/")
        self.assertTrue(self.client.login(username="asha@example.com", password="Str0ng!Pass99"))
        self.act("add")
        data = dict(full_name="Asha", phone="123", address="1 Main Road", city="Trichy", pincode="620001")
        self.assertEqual(self.client.post("/checkout/", data).status_code, 200)  # bad phone
        data["phone"] = "9876543210"
        r = self.client.post("/checkout/", data, follow=True)
        self.assertContains(r, "Order confirmation")
        order = Order.objects.get()
        qty = order.items.get().quantity
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 50 - qty)
        self.assertContains(self.client.get("/orders/"), str(order.order_id))
        self.client.force_login(User.objects.create_user("other"))
        self.assertEqual(self.client.get(f"/orders/{order.order_id}/").status_code, 404)
