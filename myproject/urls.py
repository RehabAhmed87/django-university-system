"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,   # View for obtaining JWT access and refresh tokens
    TokenRefreshView,      # View for refreshing access token using refresh token
)

urlpatterns = [
    # Admin panel route (default Django admin interface)
    path("admin/", admin.site.urls),

    # Include all URL patterns from the university app
    # These should be defined in university/urls.py
    path("api/", include("university.urls")),

    # Enables the browsable API login/logout views provided by Django REST Framework
    path("api-auth/", include("rest_framework.urls")),

    # Endpoint to obtain JWT access and refresh tokens
    # Users will send username/password here to get their tokens
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),

    # Endpoint to refresh access token using a valid refresh token
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
