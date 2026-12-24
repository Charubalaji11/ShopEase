from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from store import views as v
from store.forms import LoginForm

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", v.home, name="home"),
    path("product/<int:pk>/", v.product, name="product"),
    path("cart/", v.cart, name="cart"),
    path("cart/<int:pk>/", v.cart_update, name="cart_update"),
    path("register/", v.register, name="register"),
    path("login/", auth.LoginView.as_view(authentication_form=LoginForm), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("checkout/", v.checkout, name="checkout"),
    path("orders/", v.orders, name="orders"),
    path("orders/<uuid:order_id>/", v.order_detail, name="order"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
