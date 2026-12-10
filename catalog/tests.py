from django.test import TestCase
from django.urls import reverse

from .forms import ProductForm
from .models import Category, Product


class CatalogTests(TestCase):
    """Проверка моделей, фильтрации и валидации формы товара."""

    def setUp(self):
        self.category = Category.objects.create(
            name='Смартфоны', description='Мобильные телефоны'
        )
        self.iphone = Product.objects.create(
            category=self.category, name='iPhone 15', price=80000, stock=5
        )
        self.samsung = Product.objects.create(
            category=self.category, name='Samsung S24', price=50000, stock=0
        )

    def test_str_methods(self):
        self.assertEqual(str(self.category), 'Смартфоны')
        self.assertIn('iPhone 15', str(self.iphone))

    def _result_names(self, response):
        """Названия товаров именно в результатах выборки (без сайдбара)."""
        return [product.name for product in response.context['products']]

    def test_list_returns_active_products(self):
        response = self.client.get(reverse('catalog:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            self._result_names(response), ['iPhone 15', 'Samsung S24']
        )

    def test_filter_by_query(self):
        response = self.client.get(reverse('catalog:product_list'), {'q': 'iphone'})
        self.assertEqual(self._result_names(response), ['iPhone 15'])

    def test_filter_by_category(self):
        other = Category.objects.create(name='Ноутбуки')
        Product.objects.create(category=other, name='MacBook', price=120000, stock=2)
        response = self.client.get(
            reverse('catalog:product_list'), {'category': self.category.pk}
        )
        self.assertCountEqual(
            self._result_names(response), ['iPhone 15', 'Samsung S24']
        )

    def test_filter_by_price_and_stock(self):
        response = self.client.get(
            reverse('catalog:product_list'),
            {'min_price': 60000, 'max_price': 90000, 'in_stock': 'on'},
        )
        self.assertEqual(self._result_names(response), ['iPhone 15'])

    def test_product_price_must_be_positive(self):
        form = ProductForm(
            data={
                'category': self.category.pk,
                'name': 'Тестовый товар',
                'price': 0,
                'stock': 1,
                'photo': '',
                'description': '',
                'is_active': True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('price', form.errors)
