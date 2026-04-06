from django.contrib import admin
from .models import Coupon, Cart, CartItem, Order, OrderItem

# ------------------- Coupon -------------------
@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active", "created_at")
    list_filter = ("active",)
    search_fields = ("code",)


# ------------------- Cart Items Inline -------------------
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ("subtotal_display", "product", "quantity")

    def subtotal_display(self, obj):
        return obj.subtotal()
    subtotal_display.short_description = "Subtotal"


# ------------------- Cart -------------------
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total_price_display", "created_at")
    inlines = [CartItemInline]

    def total_price_display(self, obj):
        return obj.total_price()
    total_price_display.short_description = "Total Price"


# ------------------- Order Items Inline -------------------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


# ------------------- Order -------------------


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "payment_status")  # <-- replaced total_amount with total
    readonly_fields = ("subtotal", "discount", "total")  # <-- replaced total_amount
    search_fields = ("user__username", "id")
    list_filter = ("status", "payment_status")

