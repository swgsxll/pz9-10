from decimal import Decimal

from django.db import models
from django.db.models import F, Sum
from django.urls import reverse

from catalog.models import Product


class Customer(models.Model):
    """Сущность «Покупатель» (ФИО, email, телефон, адрес)."""

    full_name = models.CharField('ФИО покупателя', max_length=150)
    email = models.EmailField('Email', unique=True)
    phone = models.CharField('Телефон', max_length=25)
    address = models.TextField('Адрес доставки')

    class Meta:
        verbose_name = 'Покупатель'
        verbose_name_plural = 'Покупатели'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.phone})'


class Order(models.Model):
    """Сущность «Заказ» (дата, статус, сумма).

    Связи:
      * Customer 1:N Order — у покупателя много заказов;
      * Product M:N Order — через связующую модель OrderItem.
    """

    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('paid', 'Оплачен'),
        ('shipped', 'Передан в доставку'),
        ('completed', 'Выполнен'),
        ('canceled', 'Отменён'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='orders',
        verbose_name='Покупатель',
    )
    products = models.ManyToManyField(
        Product,
        through='OrderItem',
        related_name='orders',
        verbose_name='Товары в заказе',
    )
    created_at = models.DateTimeField('Дата оформления', auto_now_add=True)
    status = models.CharField(
        'Статус заказа', max_length=20, choices=STATUS_CHOICES, default='new'
    )
    total_amount = models.DecimalField(
        'Сумма заказа, ₽', max_digits=12, decimal_places=2, default=0
    )

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return (
            f'Заказ №{self.pk} от {self.created_at:%d.%m.%Y} '
            f'({self.get_status_display()})'
        )

    def get_absolute_url(self):
        return reverse('orders:order_detail', kwargs={'pk': self.pk})

    def recalculate_total(self):
        """Пересчитывает сумму заказа по его позициям.

        Вызывается автоматически при сохранении/удалении OrderItem,
        поэтому сумма в БД всегда согласована с составом заказа.
        """
        total = self.items.aggregate(
            total=Sum(F('price') * F('quantity'))
        )['total'] or Decimal('0.00')
        self.total_amount = total
        if self.pk:
            # update() не вызывает save() — обходим рекурсию
            Order.objects.filter(pk=self.pk).update(total_amount=total)
        return total


class OrderItem(models.Model):
    """Сущность «Позиция заказа» — связующая таблица M:N.

    Хранит товар, количество и цену на момент оформления заказа.
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Заказ',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='Товар',
    )
    quantity = models.PositiveIntegerField('Количество, шт.', default=1)
    price = models.DecimalField('Цена за единицу, ₽', max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказов'
        # В одном заказе товар встречается одной строкой
        constraints = [
            models.UniqueConstraint(
                fields=['order', 'product'], name='unique_product_per_order'
            )
        ]

    def __str__(self):
        return f'{self.product.name} × {self.quantity}'

    @property
    def subtotal(self):
        return self.price * self.quantity

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.order.recalculate_total()

    def delete(self, *args, **kwargs):
        order = self.order
        result = super().delete(*args, **kwargs)
        order.recalculate_total()
        return result
