"""Демонстрационные данные для проекта «Интернет-магазин» (вариант №4).

Запуск:
    python manage.py seed_demo
    python manage.py seed_demo --reset   # очистить и загрузить заново
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from catalog.models import Category, Product
from orders.models import Customer, Order, OrderItem

CATEGORIES = [
    ('Смартфоны', 'Мобильные телефоны и аксессуары к ним'),
    ('Ноутбуки', 'Портативные компьютеры для работы и учёбы'),
    ('Наушники', 'Наушники, гарнитуры и акустика'),
    ('Аксессуары', 'Чехлы, зарядные устройства и кабели'),
    ('Умные часы', 'Смарт-часы и фитнес-браслеты'),
]

PRODUCTS = [
    # (категория, название, цена, остаток, описание, подпись на картинке)
    ('Смартфоны', 'iPhone 15 128 ГБ', 79990, 12,
     'Смартфон Apple с чипом A16 Bionic, камерой 48 Мп и разъёмом USB-C.',
     'iPhone+15'),
    ('Смартфоны', 'Samsung Galaxy S24 256 ГБ', 69990, 8,
     'Флагман Samsung с AMOLED-экраном 120 Гц и функциями Galaxy AI.',
     'Galaxy+S24'),
    ('Смартфоны', 'Xiaomi Redmi Note 13 128 ГБ', 21990, 25,
     'Популярный смартфон с камерой 108 Мп и батареей 5000 мА·ч.',
     'Redmi+Note+13'),
    ('Ноутбуки', 'MacBook Air 13 M3 256 ГБ', 119990, 5,
     'Тонкий ноутбук Apple на чипе M3, до 18 часов автономной работы.',
     'MacBook+Air+M3'),
    ('Ноутбуки', 'ASUS Vivobook 15', 54990, 10,
     'Ноутбук для учёбы и офиса: Ryzen 5, 16 ГБ ОЗУ, SSD 512 ГБ.',
     'ASUS+Vivobook'),
    ('Ноутбуки', 'Lenovo IdeaPad 3 15', 39990, 15,
     'Практичный ноутбук с экраном 15,6" и полноразмерной клавиатурой.',
     'IdeaPad+3'),
    ('Наушники', 'AirPods Pro 2', 24990, 20,
     'Беспроводные наушники Apple с активным шумоподавлением.',
     'AirPods+Pro+2'),
    ('Наушники', 'Sony WH-1000XM5', 34990, 7,
     'Полноразмерные наушники с лучшим в классе шумоподавлением.',
     'Sony+XM5'),
    ('Наушники', 'JBL Tune 510BT', 4990, 40,
     'Недорогие накладные наушники с чистым звуком JBL Pure Bass.',
     'JBL+Tune'),
    ('Аксессуары', 'Чехол для iPhone 15', 1990, 50,
     'Силиконовый чехол с поддержкой MagSafe, защита камеры.',
     'Чехол+iPhone'),
    ('Аксессуары', 'Зарядное устройство USB-C 65 Вт', 3490, 30,
     'Быстрая зарядка для ноутбука и смартфона, кабель в комплекте.',
     'USB-C+65W'),
    ('Умные часы', 'Apple Watch SE 40 мм', 29990, 9,
     'Смарт-часы с GPS, мониторингом сна и тренировок.',
     'Apple+Watch+SE'),
    ('Умные часы', 'Huawei Watch Fit 3', 12990, 14,
     'Лёгкие смарт-часы с AMOLED-экраном и автономностью до 10 дней.',
     'Huawei+Fit+3'),
]

CUSTOMERS = [
    ('Иванов Иван Иванович', 'ivanov@example.ru', '+7 913 111-22-33',
     'Республика Хакасия, г. Абакан, ул. Пушкина, д. 10, кв. 5'),
    ('Петрова Мария Сергеевна', 'petrova@example.ru', '+7 913 222-33-44',
     'г. Абакан, ул. Ленина, д. 25, кв. 12'),
    ('Сидоров Алексей Петрович', 'sidorov@example.ru', '+7 913 333-44-55',
     'г. Черногорск, ул. Советская, д. 3, кв. 7'),
    ('Кузнецова Ольга Андреевна', 'kuznetsova@example.ru', '+7 913 444-55-66',
     'г. Абакан, ул. Кирова, д. 8, кв. 41'),
    ('Смирнов Дмитрий Николаевич', 'smirnov@example.ru', '+7 913 555-66-77',
     'г. Саяногорск, ул. Мира, д. 14, кв. 2'),
]

# (email покупателя, [(товар, количество)], статус, сколько дней назад)
ORDERS = [
    ('ivanov@example.ru', [('iPhone 15 128 ГБ', 1), ('Чехол для iPhone 15', 2)],
     'completed', 12),
    ('petrova@example.ru', [('MacBook Air 13 M3 256 ГБ', 1)], 'paid', 7),
    ('sidorov@example.ru', [('AirPods Pro 2', 1), ('Зарядное устройство USB-C 65 Вт', 1)],
     'shipped', 3),
    ('kuznetsova@example.ru', [('Xiaomi Redmi Note 13 128 ГБ', 2)], 'new', 1),
    ('smirnov@example.ru', [('Sony WH-1000XM5', 1)], 'completed', 20),
    ('ivanov@example.ru', [('Apple Watch SE 40 мм', 1)], 'canceled', 30),
]


class Command(BaseCommand):
    help = 'Заполняет базу демонстрационными данными (категории, товары, покупатели, заказы).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Удалить существующие данные перед загрузкой демо-данных.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Customer.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write(self.style.WARNING('Старые данные удалены.'))

        categories = {}
        for name, description in CATEGORIES:
            category, _ = Category.objects.update_or_create(
                name=name, defaults={'description': description}
            )
            categories[name] = category

        products = {}
        for category_name, name, price, stock, description, photo_text in PRODUCTS:
            product, _ = Product.objects.update_or_create(
                name=name,
                defaults={
                    'category': categories[category_name],
                    'price': price,
                    'stock': stock,
                    'description': description,
                    'photo': (
                        'https://placehold.co/600x400/1e3a8a/ffffff'
                        f'?text={photo_text}'
                    ),
                    'is_active': True,
                },
            )
            products[name] = product

        customers = {}
        for full_name, email, phone, address in CUSTOMERS:
            customer, _ = Customer.objects.update_or_create(
                email=email,
                defaults={
                    'full_name': full_name,
                    'phone': phone,
                    'address': address,
                },
            )
            customers[email] = customer

        if Order.objects.exists():
            self.stdout.write(
                self.style.WARNING(
                    'Заказы уже есть — пропускаю создание. '
                    'Для пересоздания используйте --reset.'
                )
            )
        else:
            for email, items, status, days_ago in ORDERS:
                order = Order.objects.create(
                    customer=customers[email],
                    status=status,
                )
                for product_name, quantity in items:
                    product = products[product_name]
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=product.price,
                    )
                # Сдвигаем дату оформления в прошлое для наглядной статистики
                Order.objects.filter(pk=order.pk).update(
                    created_at=timezone.now() - timedelta(days=days_ago)
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Готово: категорий — {Category.objects.count()}, '
                f'товаров — {Product.objects.count()}, '
                f'покупателей — {Customer.objects.count()}, '
                f'заказов — {Order.objects.count()}.'
            )
        )
