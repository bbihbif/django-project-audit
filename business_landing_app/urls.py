from django.urls import path

from .api import BookingRequestAPIView
from . import views


app_name = "business_landing_app"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("api/v1/bookings/", BookingRequestAPIView.as_view(), name="booking_request_api"),
]
