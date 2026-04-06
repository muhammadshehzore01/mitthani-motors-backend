from django.urls import path
from . import views

urlpatterns = [
    path("", views.service_list, name="service-list"),
    path("book/", views.create_booking, name="service-book"),
    path("<slug:slug>/", views.service_detail, name="service-detail"),
    
]
