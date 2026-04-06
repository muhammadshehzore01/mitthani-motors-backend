from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Service, Booking
from .serializers import ServiceSerializer
import json


@api_view(["GET"])
def service_list(request):
    services = Service.objects.all().order_by("-featured", "-created_at")
    serializer = ServiceSerializer(services, many=True, context={"request": request})
    return Response(serializer.data)

@api_view(["GET"])
def service_detail(request, slug):
    try:
        service = Service.objects.get(slug=slug)
    except Service.DoesNotExist:
        return Response({"detail": "Service not found"}, status=status.HTTP_404_NOT_FOUND)

    serializer = ServiceSerializer(service, context={"request": request})
    return Response(serializer.data)


@csrf_exempt
def create_booking(request):
    """
    Endpoint: POST /api/services/book/
    Payload example:
    {
        "service": 1,
        "name": "Ali Khan",
        "contact": "03xx-xxxxxxx",
        "date": "2025-11-10",
        "time": "15:30",
        "notes": "Optional notes"
    }
    """
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        data = json.loads(request.body)

        service_id = data.get("service")
        service = Service.objects.filter(id=service_id).first() if service_id else None

        booking = Booking.objects.create(
            service=service,
            name=data.get("name", ""),
            contact=data.get("contact", ""),
            date=data.get("date"),
            time=data.get("time"),
            notes=data.get("notes", "")
        )

        return JsonResponse({
            "message": "Booking confirmed",
            "booking": {
                "id": booking.id,
                "service": service.name if service else "General Booking",
                "name": booking.name,
                "contact": booking.contact,
                "date": str(booking.date),
                "time": str(booking.time),
                "notes": booking.notes
            }
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
