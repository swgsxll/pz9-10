# Шаблон отчёта по проекту (ПЗ №5–10)

> Черновик структуры. Итоговый отчёт оформляется в Word по требованиям
> «Правила оформления работ» (ТиГ).

## Титульный лист

- Учебное заведение, кафедра, дисциплина
- Тема: «Разработка веб-приложения на Django (вариант №4 — Интернет-магазин)»
- Выполнил: Гунько Иван Викторович, группа ______
- Проверил: ______________________
- Город, год

## 1. Описание сущностей и связи

| Сущность | Назначение | Атрибуты |
|---|---|---|
| Category | Категория товаров | id, name, description |
| Product | Товар каталога | id, category_id, name, price, description, stock, photo, is_active, created_at |
| Customer | Покупатель | id, full_name, email, phone, address |
| Order | Заказ | id, customer_id, created_at, status, total_amount |
| OrderItem | Позиция заказа | id, order_id, product_id, quantity, price |

ER-диаграмма: `docs/er_diagram.png`.

## 2. Типы связей

| Связь | Тип | Реализация в Django | on_delete |
|---|---|---|---|
| Category → Product | 1:N | `ForeignKey` | `PROTECT` |
| Customer → Order | 1:N | `ForeignKey` | `PROTECT` |
| Order → OrderItem | 1:N | `ForeignKey` | `CASCADE` |
| Product → OrderItem | 1:N | `ForeignKey` | `PROTECT` |
| Product ↔ Order | M:N | `ManyToManyField(through='OrderItem')` | — |

## 3. Структура проекта

```
shop_project/
├── manage.py
├── shop/          # настройки, корневые URL
├── core/          # главная, статистика
├── catalog/       # категории, товары, фильтры, формы
├── orders/        # покупатели, заказы, позиции
├── templates/     # HTML-шаблоны
└── static/        # CSS
```

## 4. Реализация модулей

- `catalog/models.py` — Category, Product.
- `orders/models.py` — Customer, Order, OrderItem, пересчёт суммы.
- `catalog/forms.py` — ProductFilterForm (GET), ProductForm (POST).
- `orders/forms.py` — OrderCreateForm, валидация остатка.
- `catalog/views.py` — ListView с фильтрами, DetailView, Create/Update/Delete.
- `orders/views.py` — список, карточка, оформление заказа в транзакции.
- `core/views.py` — главная и статистика.

## 5. Маршрутизация

| № | URL | Имя | View | Методы |
|---|---|---|---|---|
| 1 | `/` | `core:home` | HomeView | GET |
| 2 | `/stats/` | `core:stats` | StatsView | GET |
| 3 | `/products/` | `catalog:product_list` | ProductListView | GET |
| 4 | `/products/<int:pk>/` | `catalog:product_detail` | ProductDetailView | GET |
| 5 | `/products/create/` | `catalog:product_create` | ProductCreateView | GET, POST |
| 6 | `/products/<int:pk>/edit/` | `catalog:product_update` | ProductUpdateView | GET, POST |
| 7 | `/products/<int:pk>/delete/` | `catalog:product_delete` | ProductDeleteView | GET, POST |
| 8 | `/orders/` | `orders:order_list` | OrderListView | GET |
| 9 | `/orders/create/` | `orders:order_create` | OrderCreateView | GET, POST |
| 10 | `/orders/<int:pk>/` | `orders:order_detail` | OrderDetailView | GET |

## 6. Реализация представлений

- `ProductListView` — `select_related('category')`, 5 GET-фильтров, пагинация.
- `ProductDetailView` — 404 при отсутствии pk.
- `ProductCreateView` / `UpdateView` — `ProductForm`, `reverse_lazy`, `messages`.
- `ProductDeleteView` — POST-подтверждение, обработка `ProtectedError`.
- `OrderCreateView` — `transaction.atomic()`, `select_for_update()`, списание остатка.
- Оптимизация: `select_related` / `prefetch_related`.

## 7. Админ-панель

- Регистрация всех моделей, `@admin.register`.
- `list_display`, `list_filter` (категория, активность, дата, статус),
  `search_fields`, `ordering`.
- `list_select_related`, `autocomplete_fields`.
- `fieldsets`, `readonly_fields=('created_at',)`.
- Кастомные действия `@admin.action`: публикация/скрытие товаров,
  смена статуса заказов.
- Скриншоты: `docs/screenshots/10–15`.

## 8. Фильтрация (GET)

- `/products/?q=...` — `name__icontains`.
- `/products/?category=...` — FK.
- `/products/?min_price=...&max_price=...` — `gte` / `lte`.
- `/products/?in_stock=1` — `stock__gt=0`.
- Параметры комбинируются через `И`; пустые игнорируются.
- `ProductFilterForm(forms.Form)`; значения сохраняются.
- Пагинация сохраняет параметры через `request.GET.urlencode()`.

## 9. Формы (POST)

- `ProductForm(ModelForm)`: `fields`, `widgets`, `labels`;
  `clean_price()`, `clean_name()`.
- `OrderCreateForm(forms.Form)`: `clean()`, проверка остатка.
- `{% csrf_token %}`, вывод `field.errors` и `non_field_errors`.
- PRG: после POST — redirect на карточку/список.
- `messages.success` / `messages.error`.

## Приложения

- Листинги кода (`models.py`, `views.py`, `forms.py`, `admin.py`, `urls.py`).
- Скриншоты основных страниц и админки.
- ER-диаграмма.
