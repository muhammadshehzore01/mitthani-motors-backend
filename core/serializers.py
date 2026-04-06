from rest_framework import serializers
from .models import HomeHero

class HomeHeroSerializer(serializers.ModelSerializer):
    background_image_url = serializers.SerializerMethodField()

    class Meta:
        model = HomeHero
        fields = [
            "id",
            "title",
            "subtitle",
            "background_image_url",
            "cta_primary_text",
            "cta_primary_link",
            "cta_secondary_text",
            "cta_secondary_link",
        ]

    def get_background_image_url(self, obj):
        request = self.context.get("request")
        if obj.background_image and request:
            return request.build_absolute_uri(obj.background_image.url)
        elif obj.background_image:
            return obj.background_image.url
        return None
