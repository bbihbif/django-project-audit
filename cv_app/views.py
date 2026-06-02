from django.shortcuts import render

from .services import portfolio_context


def home(request):
    return render(request, 'cv_app/home.html', portfolio_context())
