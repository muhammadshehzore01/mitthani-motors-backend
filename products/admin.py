from django.contrib import admin
from .models import Category, Brand, Tag, Product, ProductImage, Review
from django.utils.html import format_html

# ------------------- Category -------------------
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug", "parent")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")
    list_filter = ("parent",)
    list_per_page = 25


# ------------------- Brand -------------------
@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "logo_preview")
    search_fields = ("name",)
    list_per_page = 25

    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" style="height:50px;"/>', obj.logo.url)
        return "-"
    logo_preview.short_description = "Logo"


# ------------------- Tag -------------------
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# ------------------- Product Image Inline -------------------
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ("image_preview",)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:80px;"/>', obj.image.url)
        return "-"
    image_preview.short_description = "Preview"


# ------------------- Review Inline -------------------
class ReviewInline(admin.TabularInline):
    model = Review
    extra = 1
    readonly_fields = ("user", "rating", "comment")


# ------------------- Product -------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "category", "brand", "price", "discount_price",
        "stock", "featured", "created_at"
    )
    list_filter = ("category", "brand", "featured")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [ProductImageInline, ReviewInline]
