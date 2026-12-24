from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import RegisterForm, CheckoutForm
from .models import Category, Product, Order

def cart_count(request):
    return {"cart_count": sum(request.session.get("cart", {}).values())}

def cart_items(request):
    """Session cart is {product_id: quantity}. Prices always come from the database."""
    cart = request.session.get("cart", {})
    items = [{"product": p, "qty": cart[str(p.pk)], "subtotal": p.price * cart[str(p.pk)]}
             for p in Product.objects.filter(pk__in=cart)]
    return items, sum(i["subtotal"] for i in items)

def home(request):
    products = Product.objects.select_related("category")
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    sort = request.GET.get("sort", "")
    if q:
        products = products.filter(name__icontains=q)
    if category.isdecimal():
        products = products.filter(category_id=category)
    products = products.order_by({"low": "price", "high": "-price"}.get(sort, "pk"), "pk")
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "store/home.html", {
        "page": Paginator(products, 12).get_page(request.GET.get("page")),
        "categories": Category.objects.all(), "q": q, "category": category,
        "sort": sort, "params": params.urlencode()})

def product(request, pk):
    return render(request, "store/product.html", {"p": get_object_or_404(Product, pk=pk)})

def cart(request):
    items, total = cart_items(request)
    return render(request, "store/cart.html", {"items": items, "total": total})

@require_POST
def cart_update(request, pk):
    cart = request.session.get("cart", {})
    key, action = str(pk), request.POST.get("action")
    if action == "remove":
        cart.pop(key, None)
    else:
        p = get_object_or_404(Product, pk=pk)
        qty = cart.get(key, 0) + (-1 if action == "decrease" else 1)
        if qty > p.stock:
            messages.error(request, f"Only {p.stock} of {p.name} in stock.")
            qty = p.stock
        if qty > 0:
            cart[key] = qty
        else:
            cart.pop(key, None)
        if action == "add" and qty > 0:
            messages.success(request, f"{p.name} is in your cart.")
    request.session["cart"] = cart
    return redirect("cart")

def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())  # keeps the guest's cart
        return redirect("cart")
    return render(request, "registration/form.html", {"form": form, "title": "Create account", "button": "Create account"})

class OutOfStock(Exception):
    pass

@login_required
def checkout(request):
    items, total = cart_items(request)
    if not items:
        return redirect("cart")
    form = CheckoutForm(request.POST or None, initial={"full_name": request.user.first_name})
    if form.is_valid():
        try:
            with transaction.atomic():  # all or nothing
                order = form.save(commit=False)
                order.user, order.total = request.user, total
                order.save()
                for i in items:
                    p, qty = i["product"], i["qty"]
                    if not Product.objects.filter(pk=p.pk, stock__gte=qty).update(stock=F("stock") - qty):
                        raise OutOfStock(p.name)
                    order.items.create(product=p, name=p.name, price=p.price, quantity=qty)
        except OutOfStock as e:
            messages.error(request, f"Not enough stock for {e}. Reduce the quantity.")
            return redirect("cart")
        request.session["cart"] = {}
        messages.success(request, "Order placed.")
        return redirect("order", order.order_id)
    return render(request, "store/checkout.html", {"form": form, "items": items, "total": total})

@login_required
def orders(request):
    return render(request, "store/orders.html", {"orders": Order.objects.filter(user=request.user)})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, "store/order.html", {"order": order})
