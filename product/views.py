from decimal import Decimal

from django.shortcuts import render, get_object_or_404
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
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
        if product.stock < 1:
            return JsonResponse({'status': 'Product is out of stock'}, status=400)

        order_data={
            'amount': int((product.price * Decimal('100')).to_integral_value()),  # Amount in paise
            'currency': 'INR',
            'payment_capture': '1'
            }
        try:
            razorpay_order = client.order.create(data=order_data)
            Order.objects.create(
                product=product,
                user=request.user if request.user.is_authenticated else None,
                total_price=product.price,
                razorpay_order_id=razorpay_order['id'],
            )
            return JsonResponse({
                'order_id': razorpay_order['id'],
                'razorpay_key_id': RAZORPAY_KEY_ID,
                'product_name': product.name,
                'amount': order_data['amount'],
                'razorpay_callback_url': RAZORPAY_CALLBACK_URL,
            })
        except (razorpay.errors.BadRequestError,
                razorpay.errors.GatewayError,
                razorpay.errors.ServerError) as exc:
            return JsonResponse({'status': 'Unable to create payment order', 'detail': str(exc)}, status=502)


@method_decorator(csrf_exempt, name='dispatch')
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

