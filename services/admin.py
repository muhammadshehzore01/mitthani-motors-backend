from django.contrib import admin
from .models import Service, ServiceImage, ServiceCategory, Booking

# Inline for service images
class ServiceImageInline(admin.TabularInline):
    model = ServiceImage
    extra = 1
    readonly_fields = ["image_preview"]

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="height: 100px;" />'
        return "-"
    image_preview.allow_tags = True
    image_preview.short_description = "Preview"

# Service admin
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "price", "featured", "category", "created_at"]
    list_filter = ["featured", "category", "created_at"]
    search_fields = ["name", "description", "short_description"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ServiceImageInline]

# Service category admin
@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}

# Optional: Service images standalone admin (if needed)
@admin.register(ServiceImage)
class ServiceImageAdmin(admin.ModelAdmin):
    list_display = ["service", "image_preview", "created_at"]
    readonly_fields = ["image_preview"]

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="height: 100px;" />'
        return "-"
    image_preview.allow_tags = True
    image_preview.short_description = "Preview"




@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["name", "service", "date", "time", "contact", "created_at"]
    search_fields = ["name", "contact", "service__name"]
    list_filter = ["date", "service"]