# accounts/views.py
from django.contrib.auth import get_user_model, authenticate
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    UserProfileSerializer,
    AddressSerializer,
    WishlistSerializer,
)
from .models import Address, Wishlist, UserProfile

User = get_user_model()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}

# -----------------
# Register (FBV)
# -----------------
@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        return Response({"user": UserSerializer(user).data, "tokens": tokens}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# -----------------
# Login (FBV) -> returns JWT tokens
# -----------------
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username") or request.data.get("email")
    password = request.data.get("password")
    if not username or not password:
        return Response({"detail": "Provide username/email and password"}, status=status.HTTP_400_BAD_REQUEST)

    # First try authenticate with username, then fallback to email-based auth
    user = authenticate(request, username=username, password=password)
    if user is None:
        # try email lookup if username didn't work
        try:
            user_obj = User.objects.get(email=username)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None

    if user is None:
        return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

    tokens = get_tokens_for_user(user)
    return Response({"user": UserSerializer(user).data, "tokens": tokens})

# -----------------
# Profile (GET, PUT)
# -----------------
@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated])
def profile_view(request):
    # ensure profile exists for the current user
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "GET":
        serializer = UserProfileSerializer(profile, context={"request": request})
        return Response(serializer.data)

    serializer = UserProfileSerializer(
        profile, data=request.data, partial=(request.method == "PATCH"), context={"request": request}
    )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# -----------------
# Addresses (list, create, update, delete)
# -----------------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def addresses_list_create(request):
    if request.method == "GET":
        qs = Address.objects.filter(user=request.user)
        serializer = AddressSerializer(qs, many=True)
        return Response(serializer.data)
    else:
        serializer = AddressSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["GET", "PUT", "DELETE", "PATCH"])
@permission_classes([IsAuthenticated])
def address_detail(request, pk):
    try:
        addr = Address.objects.get(pk=pk, user=request.user)
    except Address.DoesNotExist:
        return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        return Response(AddressSerializer(addr).data)
    if request.method in ("PUT", "PATCH"):
        serializer = AddressSerializer(addr, data=request.data, partial=(request.method == "PATCH"))
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    if request.method == "DELETE":
        addr.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# -----------------
# Wishlist (list, add, remove)
# -----------------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def wishlist_list_create(request):
    if request.method == "GET":
        qs = Wishlist.objects.filter(user=request.user).select_related("product")
        serializer = WishlistSerializer(qs, many=True)
        return Response(serializer.data)
    else:
        product_id = request.data.get("product_id")
        if not product_id:
            return Response({"detail": "product_id required"}, status=status.HTTP_400_BAD_REQUEST)
        # prevent duplicate
        wish, created = Wishlist.objects.get_or_create(user=request.user, product_id=product_id)
        serializer = WishlistSerializer(wish)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def wishlist_remove(request, pk):
    try:
        wish = Wishlist.objects.get(pk=pk, user=request.user)
    except Wishlist.DoesNotExist:
        return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)
    wish.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
