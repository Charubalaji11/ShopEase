from django.contrib import admin
from .models import Category, Product, Order, OrderItem
admin.site.register(Category)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "stock"]
    list_filter = ["category"]
    search_fields = ["name"]

class ItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["order_id", "user", "total", "status", "created"]
    list_editable = ["status"]
    list_filter = ["status"]
    inlines = [ItemInline]
