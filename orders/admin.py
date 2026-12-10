from django.contrib import admin

from .models import Customer, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Позиции заказа редактируются прямо в карточке заказа."""

    model = OrderItem
    extra = 1
    autocomplete_fields = ('product',)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Покупатели: поиск по ФИО/email/телефону."""

    list_display = ('full_name', 'email', 'phone', 'address')
    search_fields = ('full_name', 'email', 'phone')
    ordering = ('full_name',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Заказы: фильтры по статусу/дате/покупателю, поиск и действия."""

    list_display = (
        'id',
        'customer',
        'customer__phone',
        'status',
        'total_amount',
        'created_at',
    )
    list_filter = ('status', 'created_at', 'customer')
    search_fields = ('customer__full_name', 'customer__email', 'customer__phone')
    list_select_related = ('customer',)
    autocomplete_fields = ('customer',)
    readonly_fields = ('created_at',)
    inlines = [OrderItemInline]
    actions = ['mark_as_paid', 'mark_as_completed']
    list_per_page = 20

    fieldsets = (
        ('Клиент и статус', {'fields': ('customer', 'status')}),
        ('Финансы и время', {'fields': ('total_amount', 'created_at')}),
    )

    @admin.action(description='Отметить заказы как «Оплачен»')
    def mark_as_paid(self, request, queryset):
        updated = queryset.update(status='paid')
        self.message_user(request, f'Статус «Оплачен» установлен для {updated} заказов.')

    @admin.action(description='Отметить заказы как «Выполнен»')
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'Выполнено заказов: {updated}')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Позиции заказов — отдельный раздел админки."""

    list_display = ('order', 'product', 'quantity', 'price')
    list_select_related = ('order', 'product')
    search_fields = ('order__id', 'product__name')
