# backend\products\urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("categories/", views.category_list, name="category_list"),
    path("categories/<int:pk>/", views.category_detail, name="category_detail"),

    path("brands/", views.brand_list, name="brand_list"),

    path("", views.product_list, name="product_list"),
    path("<slug:slug>/", views.product_detail, name="product_detail"),

    path("/<int:product_id>/reviews/", views.product_reviews, name="product_reviews"),
]
