from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import HomeHero
from .serializers import HomeHeroSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def home_hero_list(request):
    """
    Return all active HomeHero entries (usually only 1).
    """
    heroes = HomeHero.objects.filter(active=True).order_by("-updated_at")
    serializer = HomeHeroSerializer(heroes, many=True, context={"request": request})
    return Response(serializer.data)
