# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("profile/", views.profile_view, name="profile"),
    path("addresses/", views.addresses_list_create, name="addresses"),
    path("addresses/<int:pk>/", views.address_detail, name="address_detail"),
    path("wishlist/", views.wishlist_list_create, name="wishlist"),
    path("wishlist/<int:pk>/", views.wishlist_remove, name="wishlist_remove"),
]
