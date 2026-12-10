from django.db.models import Count, Sum
from django.views.generic import TemplateView

from catalog.models import Category, Product
from orders.models import Customer, Order


class HomeView(TemplateView):
    """Главная страница интернет-магазина (приветствие и витрина)."""

    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_products'] = (
            Product.objects.select_related('category')
            .filter(is_active=True, stock__gt=0)[:6]
        )
        context['categories'] = Category.objects.annotate(
            products_count=Count('products')
        )
        return context


class StatsView(TemplateView):
    """Страница статистики по магазину."""

    template_name = 'core/stats.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.annotate(
            products_count=Count('products')
        )
        context['orders_count'] = Order.objects.count()
        context['customers_count'] = Customer.objects.count()
        context['total_revenue'] = (
            Order.objects.aggregate(total=Sum('total_amount'))['total'] or 0
        )
        return context
