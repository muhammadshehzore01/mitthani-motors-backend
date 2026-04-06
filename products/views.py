from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Category, Brand, Product, Review
from .serializers import (
    CategorySerializer,
    BrandSerializer,
    ProductSerializer,
    ReviewSerializer,
)


# -------------------------
# CATEGORY VIEWS
# -------------------------
@api_view(["GET"])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def category_detail(request, pk):
    try:
        category = Category.objects.get(pk=pk)
    except Category.DoesNotExist:
        return Response({"error": "Category not found"}, status=404)

    serializer = CategorySerializer(category)
    return Response(serializer.data)


# -------------------------
# BRAND VIEWS
# -------------------------
@api_view(["GET"])
def brand_list(request):
    brands = Brand.objects.all()
    serializer = BrandSerializer(brands, many=True)
    return Response(serializer.data)


# -------------------------
# PRODUCT VIEWS
# -------------------------
@api_view(["GET"])
def product_list(request):
    """
    ?search=keyword
    ?category=category_id
    ?brand=brand_id
    """
    products = Product.objects.all()

    search = request.GET.get("search")
    if search:
        products = products.filter(name__icontains=search)

    category_id = request.GET.get("category")
    if category_id:
        products = products.filter(category_id=category_id)

    brand_id = request.GET.get("brand")
    if brand_id:
        products = products.filter(brand_id=brand_id)

    serializer = ProductSerializer(products, many=True, context={"request": request})  # <-- added context
    return Response(serializer.data)

@api_view(["GET"])
def product_detail(request, slug):
    try:
        product = Product.objects.get(slug=slug)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)

    serializer = ProductSerializer(product, context={"request": request})
    return Response(serializer.data)
# -------------------------
# REVIEW VIEWS
# -------------------------
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def product_reviews(request, product_id):
    if request.method == "GET":
        reviews = Review.objects.filter(product_id=product_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    elif request.method == "POST":
        serializer = ReviewSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user, product_id=product_id)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
