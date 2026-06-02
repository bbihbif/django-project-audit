from django.urls import path

from .api import PortfolioAPIView
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('api/v1/portfolio/', PortfolioAPIView.as_view(), name='portfolio_api'),
]
