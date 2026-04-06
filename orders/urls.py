# orders/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/", views.cart_add_item, name="cart_add"),
    path("cart/item/<int:pk>/", views.cart_item_update_delete, name="cart_item_ud"),
    path("cart/apply-coupon/", views.cart_apply_coupon, name="cart_apply_coupon"),
    path("merge-cart/", views.merge_cart, name="merge-cart"),
    path("create/", views.create_order, name="create_order"),
    path("", views.orders_list, name="orders_list"),
    path("<int:pk>/", views.order_detail, name="order_detail"),
]
