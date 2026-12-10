from django.contrib import admin
from django.db.models import Count

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Админка категорий: список с количеством товаров и поиском."""

    list_display = ('name', 'products_count', 'description')
    search_fields = ('name', 'description')
    ordering = ('name',)

    def get_queryset(self, request):
        # Один запрос с COUNT вместо отдельного запроса на каждую строку
        return super().get_queryset(request).annotate(products_count=Count('products'))

    @admin.display(description='Товаров', ordering='products_count')
    def products_count(self, obj):
        return obj.products_count


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Главная модель проекта: список, фильтры, поиск и массовые действия."""

    list_display = ('name', 'category', 'price', 'stock', 'is_active', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description', 'category__name')
    list_select_related = ('category',)
    autocomplete_fields = ('category',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    actions = ['mark_active', 'mark_inactive']
    list_per_page = 20

    fieldsets = (
        (
            'Основная информация',
            {'fields': ('category', 'name', 'description', 'photo')},
        ),
        (
            'Цена и складской учёт',
            {'fields': ('price', 'stock', 'is_active')},
        ),
        (
            'Служебные данные',
            {'fields': ('created_at',), 'classes': ('collapse',)},
        ),
    )

    @admin.action(description='Опубликовать выбранные товары в каталоге')
    def mark_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'Активировано товаров: {updated}')

    @admin.action(description='Скрыть выбранные товары из каталога')
    def mark_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'Скрыто товаров: {updated}')
