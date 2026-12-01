from django.contrib import admin
from .models import Product, Order
# Register your models here.

class ProductAdmin(admin.ModelAdmin):
    list_display = ['id','name', 'price', 'description', 'stock']
    list_filter = ['price']
    search_fields = ['name', 'description']
    # list_editable = ['price', 'stock']
    # list_display_links = ['id', 'full_name']
    ordering = ['id']

class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'quantity', 'total_price',
                     'is_paid', 'created_at']
    list_filter = ['is_paid', 'created_at']
    search_fields = ['user__username', 'product__name']
    ordering = ['-created_at']

admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)