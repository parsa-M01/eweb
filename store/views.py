from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from .models import Category, Product, ProductVariant, Order, OrderItem
import random

# ---------- PRODUCT VIEWS ----------
from django.db.models import Min, Max

def product_list(request, category_id=None):
    products = Product.objects.all().prefetch_related("images", "variants")
    categories = Category.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)

    # Annotate price ranges
    products = products.annotate(
        min_price=Min("variants__price"),
        max_price=Max("variants__price"),
    )

    # Attach extra convenience fields for template
    for product in products:
        product.first_image = product.images.first()  # ✅ now correct
        product.colors = product.variants.values_list("color__name", flat=True).distinct()
        product.sizes = product.variants.values_list("size__name", flat=True).distinct()

    return render(
        request,
        "shop/product_list.html",
        {"products": products, "categories": categories},
    )


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    variants = product.variants.all()

    colors = variants.values_list("color__name", flat=True).distinct()
    sizes = variants.values_list("size__name", flat=True).distinct()

    price_range = variants.aggregate(
        min_price=Min("price"),
        max_price=Max("price")
    )


    return render(
        request,
        "shop/product_detail.html",
        {
            "product": product,
            "variants": variants,
            "colors": colors,
            "sizes": sizes,
            "min_price": price_range["min_price"],
            "max_price": price_range["max_price"],
        },
    )


# ---------- CART VIEWS ----------

def add_to_cart(request, variant_id):
    """Add a ProductVariant to session cart."""
    variant = get_object_or_404(ProductVariant, id=variant_id)
    cart = request.session.get("cart", {})

    cart_key = str(variant.id)

    if cart_key in cart:
        cart[cart_key]["quantity"] += 1
    else:
        cart[cart_key] = {
            "title": variant.product.title,
            "price": variant.price,
            "quantity": 1,
            "color": variant.color.name,
            "size": variant.size.name,
            "image": variant.product.images.first().image.url if variant.product.images.exists() else "",
        }

    request.session["cart"] = cart
    return redirect("cart_detail")


def cart_detail(request):
    cart = request.session.get("cart", {})
    total = sum(item["price"] * item["quantity"] for item in cart.values())
    return render(request, "shop/cart_detail.html", {"cart": cart, "total": total})


def remove_from_cart(request, cart_key):
    cart = request.session.get("cart", {})
    if cart_key in cart:
        del cart[cart_key]
        request.session["cart"] = cart
    return redirect("cart_detail")


# ---------- CHECKOUT ----------

class CheckoutView(View):
    def get(self, request):
        cart = request.session.get("cart", {})
        total = sum(item["price"] * item["quantity"] for item in cart.values())
        return render(request, "shop/checkout.html", {"cart": cart, "total": total})

    def post(self, request):
        cart = request.session.get("cart", {})
        if not cart:
            return redirect("product_list")

        name = request.POST.get("name")
        email = request.POST.get("email")
        address = request.POST.get("address")

        order = Order.objects.create(
            customer_name=name,
            customer_email=email,
            customer_address=address,
        )

        for variant_id, item in cart.items():
            variant = get_object_or_404(ProductVariant, id=variant_id)
            OrderItem.objects.create(order=order, variant=variant, quantity=item["quantity"])

        request.session["cart"] = {}

        total = sum(item["price"] * item["quantity"] for item in cart.values())
        return render(request, "shop/order_success.html", {"order": order, "total": total})
