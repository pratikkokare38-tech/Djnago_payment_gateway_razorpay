from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import Product, Order


class PaymentViewTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name='Test Product',
            price=Decimal('499.50'),
            description='Test',
            stock=5,
        )

    @patch('product.views.client')
    def test_create_payment_accepts_guest_and_uses_paise(self, mock_client):
        mock_client.order.create.return_value = {'id': 'order_test'}

        response = self.client.post(reverse('create_payment', args=[self.product.id]))

        self.assertEqual(response.status_code, 200)
        mock_client.order.create.assert_called_once_with(
            data={'amount': 49950, 'currency': 'INR', 'payment_capture': '1'}
        )
        order = Order.objects.get(razorpay_order_id='order_test')
        self.assertIsNone(order.user)
        self.assertFalse(order.is_paid)

    @patch('product.views.client')
    def test_payment_callback_verifies_signature(self, mock_client):
        order = Order.objects.create(
            product=self.product,
            total_price=self.product.price,
            razorpay_order_id='order_test',
        )
        mock_client.utility.verify_payment_signature.return_value = True

        response = self.client.post(reverse('payment_callback'), {
            'razorpay_order_id': 'order_test',
            'razorpay_payment_id': 'pay_test',
            'razorpay_signature': 'signature_test',
        })

        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertTrue(order.is_paid)
        self.assertEqual(order.razorpay_payment_id, 'pay_test')
