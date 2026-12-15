"""
URL configuration for product_project project.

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
from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from product.views import (
    ProductDetailAPIView,
    ProductListCreateAPIView,
    UserRegistrationAPIView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/register/', UserRegistrationAPIView.as_view(), name='user-register'),
    path('api/token/', obtain_auth_token, name='api-token-auth'),
    path('api/products/', ProductListCreateAPIView.as_view(), name='product-list-create'),
    path('api/products/<int:product_id>/', ProductDetailAPIView.as_view(), name='product-detail'),
]
