# orders/serializers.py
from rest_framework import serializers
from .models import Cart, CartItem, Coupon, Order, OrderItem
from products.serializers import ProductSerializer
from accounts.serializers import AddressSerializer

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = CartItem
        fields = ("id", "product", "quantity")

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.SerializerMethodField()
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ("id", "user", "session_key", "items", "total_items", "subtotal")

    def get_total_items(self, obj):
        return obj.total_items()

    def get_subtotal(self, obj):
        return obj.total_price()

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = "__all__"

# orders/serializers.py
from rest_framework import serializers
from .models import Cart, CartItem, Coupon, Order, OrderItem
from products.serializers import ProductSerializer
from accounts.serializers import AddressSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    class Meta:
        model = OrderItem
        fields = ("id", "product", "quantity", "price")

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    coupon = serializers.StringRelatedField()

    class Meta:
        model = Order
        fields = "__all__"
