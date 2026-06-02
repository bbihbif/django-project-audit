from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import BookingRequestSerializer


class BookingRequestAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = BookingRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            {
                "message": "Booking request validated.",
                "whatsappUrl": serializer.create_whatsapp_url(),
            },
            status=status.HTTP_202_ACCEPTED,
        )
