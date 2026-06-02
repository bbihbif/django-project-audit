from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from .services import portfolio_context


class PortfolioAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(portfolio_context())
