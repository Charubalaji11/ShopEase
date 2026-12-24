import uuid
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    class Meta:
        verbose_name_plural = "categories"
    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)])
    stock = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4,
                                 validators=[MinValueValidator(0), MaxValueValidator(5)])
    image = models.FileField(upload_to="products/",
                             validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp", "svg"])])
    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS = [(s, s) for s in ("Placed", "Shipped", "Delivered", "Cancelled")]
    order_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)
    address = models.TextField(max_length=300)
    city = models.CharField(max_length=60)
    pincode = models.CharField(max_length=6)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="Placed")
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created"]
    def __str__(self):
        return str(self.order_id)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=120)  # copied so history survives product edits
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    @property
    def subtotal(self):
        return self.price * self.quantity
