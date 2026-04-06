from django.contrib import admin
from .models import UserProfile, Address, Wishlist
from django.contrib.auth.models import User

# ------------------- UserProfile -------------------
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "avatar_preview")
    search_fields = ("user__username", "phone")
    readonly_fields = ("avatar_preview",)

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" style="height:50px;"/>', obj.avatar.url)
        return "-"
    avatar_preview.short_description = "Avatar"


# ------------------- Address -------------------
@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "city", "state", "country", "is_default")
    list_filter = ("city", "state", "country", "is_default")
    search_fields = ("full_name", "street_address", "city", "state", "postal_code")


# ------------------- Wishlist -------------------
@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("user", "product")
    search_fields = ("user__username", "product__name")
