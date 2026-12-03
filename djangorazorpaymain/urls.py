"""
URL configuration for djangorazorpaymain project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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

from product.views import product_list_view, checkout_view, createpaymentview, paymentcallbackview

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',product_list_view.as_view(), name='product_list'),
    path('checkout/<int:product_id>/', checkout_view.as_view(), name='checkout'),
    path('create_payment/<int:product_id>/', createpaymentview.as_view(), name='create_payment'),
    path('payment_callback/', paymentcallbackview.as_view(), name='payment_callback'),
]
