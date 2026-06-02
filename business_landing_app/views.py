from django.shortcuts import render


def overview(request):
    return render(request, "business_landing_app/overview.html", {"title": "G1 Driving School"})
