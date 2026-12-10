from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import ProductFilterForm, ProductForm
from .models import Category, Product


class ProductListView(ListView):
    """Каталог товаров с GET-фильтрацией и пагинацией (ПЗ №9-10, часть 2).

    Поддерживаемые GET-параметры (комбинируются через логическое И):
      ?q=          — поиск по названию (icontains);
      ?category=   — фильтр по категории (FK);
      ?min_price=  — цена от;
      ?max_price=  — цена до;
      ?in_stock=1  — только товары в наличии.
    """

    model = Product
    template_name = 'catalog/product_list.html'
    context_object_name = 'products'
    paginate_by = 6

    def get_queryset(self):
        qs = (
            super()
            .get_queryset()
            .select_related('category')      # JOIN вместо N+1 запросов
            .filter(is_active=True)
        )
        self.filter_form = ProductFilterForm(self.request.GET or None)

        if self.filter_form.is_valid():
            cd = self.filter_form.cleaned_data
            if cd.get('q'):
                qs = qs.filter(name__icontains=cd['q'].strip())
            if cd.get('category'):
                qs = qs.filter(category=cd['category'])
            if cd.get('min_price') is not None:
                qs = qs.filter(price__gte=cd['min_price'])
            if cd.get('max_price') is not None:
                qs = qs.filter(price__lte=cd['max_price'])
            if cd.get('in_stock'):
                qs = qs.filter(stock__gt=0)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = getattr(self, 'filter_form', ProductFilterForm())
        context['categories'] = Category.objects.all()
        context['selected_category'] = self.request.GET.get('category', '')

        # Сохраняем текущие GET-параметры для ссылок пагинации (без page)
        query_params = self.request.GET.copy()
        query_params.pop('page', None)
        context['querystring'] = query_params.urlencode()
        return context


class ProductDetailView(DetailView):
    """Карточка товара. Если pk не найден — автоматически 404."""

    model = Product
    template_name = 'catalog/product_detail.html'
    context_object_name = 'product'

    def get_queryset(self):
        return super().get_queryset().select_related('category')


class ProductCreateView(CreateView):
    """Добавление товара: GET — форма, POST — валидация и сохранение."""

    model = Product
    form_class = ProductForm
    template_name = 'catalog/product_form.html'
    success_url = reverse_lazy('catalog:product_list')

    def form_valid(self, form):
        messages.success(
            self.request,
            f'Товар «{form.instance.name}» успешно добавлен в каталог!',
        )
        return super().form_valid(form)


class ProductUpdateView(UpdateView):
    """Редактирование товара; после сохранения — карточка товара."""

    model = Product
    form_class = ProductForm
    template_name = 'catalog/product_form.html'

    def get_success_url(self):
        messages.success(
            self.request, f'Изменения для товара «{self.object.name}» сохранены.'
        )
        return self.object.get_absolute_url()


class ProductDeleteView(DeleteView):
    """Удаление товара с подтверждением (POST-форма, не GET)."""

    model = Product
    template_name = 'catalog/product_confirm_delete.html'
    success_url = reverse_lazy('catalog:product_list')

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except ProtectedError:
            # Товар входит в заказы, а OrderItem.product стоит на PROTECT
            messages.error(
                self.request,
                f'Товар «{self.object.name}» нельзя удалить: он есть в заказах. '
                'Сначала скройте его из каталога (is_active = False).',
            )
            return redirect(self.object.get_absolute_url())
        messages.warning(self.request, f'Товар «{self.object.name}» удалён.')
        return response
