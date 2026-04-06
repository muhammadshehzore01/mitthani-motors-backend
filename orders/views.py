# orders/views.py
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem, Coupon, Order, OrderItem
from .serializers import CartSerializer, CartItemSerializer, CouponSerializer, OrderSerializer
from products.models import Product
from accounts.models import Address

# -----------------
# Cart: get or create user's active cart
# -----------------
def _get_or_create_cart_for_user(user=None, session_key=None):
    if user and user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=user, is_active=True)
    else:
        cart, _ = Cart.objects.get_or_create(session_key=session_key, is_active=True, user=None)
    return cart

@api_view(["GET"])
@permission_classes([AllowAny])
def cart_detail(request):
    """
    If user logged in, fetch by user. If anonymous, use ?session_key=abc
    """
    session_key = request.GET.get("session_key")
    cart = _get_or_create_cart_for_user(user=request.user if request.user.is_authenticated else None, session_key=session_key)
    serializer = CartSerializer(cart)
    return Response(serializer.data)

# -----------------
# Add item to cart
# -----------------
@api_view(["POST"])
@permission_classes([AllowAny])
def cart_add_item(request):
    product_id = request.data.get("product_id")
    quantity = int(request.data.get("quantity", 1))
    session_key = request.data.get("session_key")
    if not product_id:
        return Response({"detail": "product_id required"}, status=status.HTTP_400_BAD_REQUEST)
    product = get_object_or_404(Product, pk=product_id)
    cart = _get_or_create_cart_for_user(user=request.user if request.user.is_authenticated else None, session_key=session_key)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": quantity})
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    return Response(CartSerializer(cart).data)

# -----------------
# Update cart item quantity or remove
# -----------------
@api_view(["PATCH", "DELETE"])
@permission_classes([AllowAny])
def cart_item_update_delete(request, pk):
    try:
        item = CartItem.objects.get(pk=pk)
    except CartItem.DoesNotExist:
        return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "PATCH":
        qty = int(request.data.get("quantity", item.quantity))
        if qty <= 0:
            item.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        item.quantity = qty
        item.save()
        return Response(CartItemSerializer(item).data)

    if request.method == "DELETE":
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    

# -----------------
# Merge cart
# -----------------

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def merge_cart(request):
    """
    Merge guest cart items into the logged-in user's cart.
    Frontend sends:
    {
        "items": [
            {"product_id": 1, "quantity": 2},
            {"product_id": 5, "quantity": 1}
        ]
    }
    """
    user_cart = _get_or_create_cart_for_user(user=request.user)

    items = request.data.get("items", [])
    for item in items:
        product_id = item.get("product_id")
        qty = int(item.get("quantity", 1))
        if not product_id or qty <= 0:
            continue
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            continue

        cart_item, created = CartItem.objects.get_or_create(
            cart=user_cart, product=product,
            defaults={"quantity": qty}
        )
        if not created:
            cart_item.quantity += qty
            cart_item.save()

    serializer = CartSerializer(user_cart)
    return Response(serializer.data, status=200)


# -----------------
# Apply coupon to cart
# -----------------
@api_view(["POST"])
@permission_classes([AllowAny])
def cart_apply_coupon(request):
    code = request.data.get("code")
    session_key = request.data.get("session_key")
    cart = _get_or_create_cart_for_user(user=request.user if request.user.is_authenticated else None, session_key=session_key)
    if not code:
        return Response({"detail": "code required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        coupon = Coupon.objects.get(code__iexact=code, active=True)
    except Coupon.DoesNotExist:
        return Response({"detail": "Invalid coupon"}, status=status.HTTP_400_BAD_REQUEST)
    # attach coupon on cart via metadata or set on cart (depends on model design)
    cart.metadata = cart.metadata or {}
    cart.metadata["applied_coupon"] = coupon.code
    cart.save()
    return Response({"detail": "Coupon applied", "coupon": CouponSerializer(coupon).data})

# -----------------
# Checkout / Create Order (simple, synchronous)
# -----------------
@api_view(["POST"])
@permission_classes([AllowAny])
def create_order(request):
    session_key = request.data.get("session_key")
    cart = _get_or_create_cart_for_user(user=request.user if request.user.is_authenticated else None, session_key=session_key)

    if not cart.items.exists():
        return Response({"detail": "Cart is empty"}, status=400)

    shipping_address = None
    shipping_address_id = request.data.get("shipping_address_id")
    if shipping_address_id and request.user.is_authenticated:
        shipping_address = get_object_or_404(Address, pk=shipping_address_id, user=request.user)

    # Calculate subtotal
    subtotal = sum(item.subtotal() for item in cart.items.select_related("product"))

    # Apply coupon
    coupon_code = request.data.get("coupon_code") or (cart.metadata or {}).get("applied_coupon")
    discount = 0
    coupon = None
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code__iexact=coupon_code, active=True)
            if coupon.discount_amount:
                discount = float(coupon.discount_amount)
            elif coupon.discount_percent:
                discount = subtotal * (float(coupon.discount_percent)/100)
        except Coupon.DoesNotExist:
            pass

    total = subtotal - discount

    # Create Order
    order = Order.objects.create(
        user=request.user if request.user.is_authenticated else None,
        cart=cart,
        shipping_address=shipping_address,
        subtotal=subtotal,
        discount=discount,
        total=total,
        coupon=coupon
    )

    # Copy CartItems to OrderItems
    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.discount_price or item.product.price
        )

    # Mark cart inactive
    cart.is_active = False
    cart.save()

    serializer = OrderSerializer(order)
    return Response(serializer.data, status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def orders_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)





@api_view(["GET"])
@permission_classes([IsAuthenticated])
def order_detail(request, pk):
    """
    Get details of a single order by ID for the logged-in user.
    """
    order = get_object_or_404(Order, pk=pk, user=request.user)
    serializer = OrderSerializer(order)
    return Response(serializer.data)
