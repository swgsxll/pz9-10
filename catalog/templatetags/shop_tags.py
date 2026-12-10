from django import template
from django.db.models import Avg, Count
from catalog.models import Product, Category

register = template.Library()


@register.simple_tag
def total_products():
    """Simple Tag: общее количество активных товаров."""
    return Product.objects.filter(is_active=True).count()


@register.simple_tag
def average_product_price():
    """Simple Tag: средняя цена товаров в каталоге."""
    res = Product.objects.filter(is_active=True).aggregate(avg=Avg('price'))
    return round(res['avg'] or 0, 2)


@register.inclusion_tag('catalog/tags/popular_products.html')
def show_popular_products(count=4):
    """Inclusion Tag: виджет популярных товаров (по количеству заказов)."""
    products = Product.objects.filter(is_active=True).annotate(
        orders_cnt=Count('order_items')
    ).order_by('-orders_cnt', '-created_at')[:count]
    return {'products': products}


@register.inclusion_tag('catalog/tags/category_sidebar.html', takes_context=True)
def show_category_sidebar(context):
    """Inclusion Tag: боковая панель фильтрации по категориям."""
    return {
        'categories': Category.objects.annotate(cnt=Count('products')),
        'selected_category': context.get('selected_category', ''),
    }


@register.filter
def currency(value):
    """Custom Filter: форматирование цены с разделителями и знаком ₽."""
    try:
        return f"{float(value):,.2f} ₽".replace(',', ' ')
    except (ValueError, TypeError):
        return value


@register.filter
def stock_badge(value):
    """Custom Filter: текстовый статус остатка на складе."""
    try:
        qty = int(value)
        if qty == 0:
            return "Нет в наличии"
        elif qty < 5:
            return f"Заканчивается ({qty} шт.)"
        return f"В наличии ({qty} шт.)"
    except (ValueError, TypeError):
        return "Неизвестно"
