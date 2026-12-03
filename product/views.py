from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404
from django.views import View
from .models import Product, Order

import razorpay
from djangorazorpaymain.settings import RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, RAZORPAY_CALLBACK_URL

from django.http import JsonResponse

client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

class product_list_view(View):
    def get(self, request):
        products = Product.objects.all()
        return render(request, 'product/product_list.html', {'products': products})

class checkout_view(View):
    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        return render(request, 'product/checkout.html', {'product': product})

class createpaymentview(View):
    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        order_data={
            'amount': int(product.price * 100),  # Amount in paise
            'currency': 'INR',
            'payment_capture': '1'
            }
        razorpay_order = client.order.create(data=order_data)
        # Create an order for the product
        order = Order.objects.create(product=product,
                                      user=request.user,
                                      total_price=product.price,
                                      razorpay_order_id=razorpay_order['id'])
        # Redirect to payment gateway or confirmation page
        return JsonResponse({
            'order_id': razorpay_order['id'],
            'razorpay_key_id': RAZORPAY_KEY_ID,
            'product_name': product.name,
            'amount': order_data['amount'],
            'razorpay_callback_url': RAZORPAY_CALLBACK_URL,
        })


class paymentcallbackview(View):
    def post(self, request):
        if "razorpay_signature" in request.POST:
            order_id = request.POST.get('razorpay_order_id')
            razorpay_payment_id = request.POST.get('razorpay_payment_id')
            razorpay_signature = request.POST.get('razorpay_signature')

            order = get_object_or_404(Order, razorpay_order_id=order_id)
            # Verify the payment signature
            if client.utility.verify_payment_signature({
                'razorpay_order_id': order_id, 
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            }):
                order.razorpay_payment_id = razorpay_payment_id
                order.razorpay_signature = razorpay_signature
                order.is_paid = True
                order.save()
                return JsonResponse({'status': 'Payment successful'})
            else:
                return JsonResponse({'status': 'Payment verification failed'}, status=400)

        return JsonResponse({'status': 'Invalid request'}, status=400)

