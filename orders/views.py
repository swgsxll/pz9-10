from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.urls import reverse_lazy
from django.views.generic import DetailView, FormView, ListView

from catalog.models import Product

from .forms import OrderCreateForm
from .models import Customer, Order, OrderItem


class OrderListView(ListView):
    """Список оформленных заказов."""

    model = Order
    template_name = 'orders/order_list.html'
    context_object_name = 'orders'
    paginate_by = 10

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('customer')
            .prefetch_related('items__product')
        )


class OrderDetailView(DetailView):
    """Карточка заказа с составом и итоговой суммой."""

    model = Order
    template_name = 'orders/order_detail.html'
    context_object_name = 'order'

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('customer')
            .prefetch_related('items__product')
        )


class OrderCreateView(FormView):
    """Оформление заказа — POST /orders/create/ (ПЗ №9-10, часть 3).

    В одной транзакции:
      1) находим или создаём покупателя по email;
      2) создаём заказ и позицию заказа;
      3) списываем товар со склада.

    Либо выполняются все шаги, либо ни один — это гарантирует
    transaction.atomic().
    """

    template_name = 'orders/order_form.html'
    form_class = OrderCreateForm
    success_url = reverse_lazy('orders:order_list')

    def get_initial(self):
        initial = super().get_initial()
        product_id = self.request.GET.get('product')
        if product_id and product_id.isdigit():
            initial['product'] = int(product_id)
        return initial

    def form_valid(self, form):
        cd = form.cleaned_data
        product = cd['product']
        quantity = cd['quantity']

        with transaction.atomic():
            # Перечитываем товар с блокировкой строки, чтобы остаток
            # не ушёл в минус при одновременных заказах.
            product = Product.objects.select_for_update().get(pk=product.pk)
            if quantity > product.stock:
                form.add_error(
                    'quantity',
                    f'Недостаточно товара на складе. Доступно: {product.stock} шт.',
                )
                return self.form_invalid(form)

            customer, _ = Customer.objects.update_or_create(
                email=cd['email'].lower(),
                defaults={
                    'full_name': cd['full_name'],
                    'phone': cd['phone'],
                    'address': cd['address'],
                },
            )
            total = product.price * quantity
            order = Order.objects.create(
                customer=customer,
                status='new',
                total_amount=total,
            )
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price,
            )
            # F-выражение — атомарное списание остатка
            Product.objects.filter(pk=product.pk).update(stock=F('stock') - quantity)

        self.order = order
        messages.success(
            self.request,
            f'Заказ №{order.pk} на сумму {total} ₽ успешно оформлен!',
        )
        return super().form_valid(form)

    def get_success_url(self):
        """После POST — редирект на карточку созданного заказа (PRG)."""
        order = getattr(self, 'order', None)
        if order is not None:
            return order.get_absolute_url()
        return super().get_success_url()
