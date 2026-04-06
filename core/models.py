# core/models.py
from django.db import models










class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True




from django.db import models

class HomeHero(models.Model):
    title = models.CharField(max_length=200, help_text="Main hero title")
    subtitle = models.TextField(help_text="Subtitle or description")
    background_image = models.ImageField(upload_to="hero/", blank=True, null=True)
    cta_primary_text = models.CharField(max_length=50, default="Browse Products")
    cta_primary_link = models.CharField(max_length=200, default="/products")
    cta_secondary_text = models.CharField(max_length=50, default="Learn More")
    cta_secondary_link = models.CharField(max_length=200, default="/about")
    active = models.BooleanField(default=True, help_text="Show this hero on homepage")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Home Hero"
        verbose_name_plural = "Home Heroes"

    def __str__(self):
        return self.title
