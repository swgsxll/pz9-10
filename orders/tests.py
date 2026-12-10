from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product

from .models import Customer, Order, OrderItem


class OrderCreateTests(TestCase):
    """Проверка оформления заказа: транзакция, остаток, сумма."""

    def setUp(self):
        self.category = Category.objects.create(name='Смартфоны')
        self.product = Product.objects.create(
            category=self.category, name='iPhone 15', price=80000, stock=3
        )
        self.url = reverse('orders:order_create')
        self.data = {
            'full_name': 'Иванов Иван Иванович',
            'email': 'ivanov@example.ru',
            'phone': '+7 913 111-22-33',
            'address': 'г. Абакан, ул. Пушкина, 10',
            'product': self.product.pk,
            'quantity': 2,
        }

    def test_order_created_and_stock_decremented(self):
        response = self.client.post(self.url, self.data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Customer.objects.count(), 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)

    def test_order_total_is_correct(self):
        self.client.post(self.url, self.data)
        order = Order.objects.first()
        self.assertEqual(order.total_amount, 160000)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.first().subtotal, 160000)

    def test_insufficient_stock_shows_error(self):
        data = dict(self.data, quantity=10)
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Недостаточно товара')
        self.assertEqual(Order.objects.count(), 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_repeat_order_reuses_customer(self):
        self.client.post(self.url, self.data)
        self.client.post(self.url, dict(self.data, quantity=1))
        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(Order.objects.count(), 2)

    def test_order_detail_page(self):
        self.client.post(self.url, self.data)
        order = Order.objects.first()
        response = self.client.get(
            reverse('orders:order_detail', kwargs={'pk': order.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Иванов Иван Иванович')
        self.assertContains(response, 'iPhone 15')
