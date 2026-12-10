from django.db import models
from django.urls import reverse


class Category(models.Model):
    """Сущность «Категория»: название и описание.

    Связь: Category 1:N Product (одна категория — много товаров).
    """

    name = models.CharField('Название категории', max_length=100, unique=True)
    description = models.TextField('Описание', blank=True, default='')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Ссылка на каталог с фильтром по этой категории."""
        return f"{reverse('catalog:product_list')}?category={self.pk}"


class Product(models.Model):
    """Сущность «Товар».

    Поля варианта №4: название, цена, описание, остаток, фото.
    Дополнительно: признак активности и дата добавления (нужны для
    фильтрации, сортировки и админки по ПЗ №9-10).
    """

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,          # нельзя удалить категорию с товарами
        related_name='products',           # category.products.all()
        verbose_name='Категория',
    )
    name = models.CharField('Название товара', max_length=150, unique=True)
    price = models.DecimalField('Цена, ₽', max_digits=10, decimal_places=2)
    description = models.TextField('Описание', blank=True, default='')
    stock = models.PositiveIntegerField('Остаток на складе, шт.', default=0)
    photo = models.URLField(
        'Ссылка на фото',
        blank=True,
        default='https://placehold.co/600x400?text=Product',
    )
    is_active = models.BooleanField('Активен в каталоге', default=True)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.price} ₽)'

    def get_absolute_url(self):
        """Карточка товара — используется CreateView/UpdateView и шаблонами."""
        return reverse('catalog:product_detail', kwargs={'pk': self.pk})

    @property
    def in_stock(self):
        """Есть ли товар на складе (удобно в шаблонах)."""
        return self.stock > 0
