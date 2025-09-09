from django.urls import path
from . import views

urlpatterns = [
    # ---------- Product ----------
    path("", views.product_list, name="product_list"),
    path("category/<int:category_id>/", views.product_list, name="product_list_by_category"),
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),

    # ---------- Cart ----------
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:variant_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<str:cart_key>/", views.remove_from_cart, name="remove_from_cart"),

    # ---------- Checkout ----------
    path("checkout/", views.CheckoutView.as_view(), name="checkout"),
    # Order success is handled in CheckoutView.post
]
