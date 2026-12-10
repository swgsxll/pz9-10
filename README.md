# ПЗ №9–10 — Админ-панель, фильтрация и формы

**Вариант №4 — Интернет-магазин**  
Дисциплина: «Технология и разработка информационных систем»  
Студент: Гунько Иван Викторович, группа АБД-41

Итоговый проект по практическим занятиям №5–10: интернет-магазин
«ТехноМаркет» на Django 5.2.

## Что реализовано в этой части

### Админ-панель

- все модели зарегистрированы через `@admin.register`;
- для главной модели (`Product`) настроены:
  - `list_display` — название, категория, цена, остаток, активность, дата;
  - `list_filter` — категория, активность, дата добавления;
  - `search_fields` — название, описание, название категории;
  - `ordering`, `list_select_related`, `autocomplete_fields`;
  - `fieldsets` — группировка полей по смыслу;
  - `readonly_fields = ('created_at',)`;
  - массовые действия `@admin.action`: опубликовать/скрыть товары;
- для заказов: `list_display` с полем связанной модели `customer__phone`,
  фильтры по статусу/дате/покупателю, поиск, inline-редактирование позиций,
  действия «Оплачен» и «Выполнен»;
- категории: список с аннотацией количества товаров;
- создан суперпользователь.

### GET-фильтрация

`ProductListView` поддерживает четыре фильтра, которые комбинируются через «И»:

| Параметр | Что делает |
|---|---|
| `?q=` | поиск по названию (`name__icontains`) |
| `?category=` | фильтр по категории (FK) |
| `?min_price=` / `?max_price=` | диапазон цены (`gte` / `lte`) |
| `?in_stock=1` | только товары в наличии (`stock__gt=0`) |

- форма фильтрации — `ProductFilterForm(forms.Form)`, а не `ModelForm`;
- шаблон выводит форму методом `GET`, без `{% csrf_token %}`;
- введённые значения сохраняются после отправки;
- пагинация сохраняет GET-параметры через `request.GET.urlencode()`;
- при пустом результате выводится сообщение «Ничего не найдено».

### POST-формы

- `ProductCreateView` / `ProductUpdateView` — `ModelForm` с `fields`, `widgets`,
  `labels`, `success_url` через `reverse_lazy`, сообщения `messages.success`;
- `ProductDeleteView` — удаление с подтверждением через POST;
- `OrderCreateView` — оформление заказа в `transaction.atomic()`,
  списание остатка, проверка количества;
- кастомная валидация:
  - `clean_price()` — цена строго больше нуля;
  - `clean_name()` — минимум 2 символа;
  - `clean()` в форме заказа — количество не больше остатка;
- ошибки выводятся в шаблоне (`field.errors`, `non_field_errors`),
  данные формы не теряются;
- после успешного POST — redirect (PRG), сообщение через `messages`.

## Маршруты

| № | URL | Имя | View | Методы |
|---|---|---|---|---|
| 1 | `/` | `core:home` | `HomeView` | GET |
| 2 | `/stats/` | `core:stats` | `StatsView` | GET |
| 3 | `/products/` | `catalog:product_list` | `ProductListView` | GET |
| 4 | `/products/<int:pk>/` | `catalog:product_detail` | `ProductDetailView` | GET |
| 5 | `/products/create/` | `catalog:product_create` | `ProductCreateView` | GET, POST |
| 6 | `/products/<int:pk>/edit/` | `catalog:product_update` | `ProductUpdateView` | GET, POST |
| 7 | `/products/<int:pk>/delete/` | `catalog:product_delete` | `ProductDeleteView` | GET, POST |
| 8 | `/orders/` | `orders:order_list` | `OrderListView` | GET |
| 9 | `/orders/create/` | `orders:order_create` | `OrderCreateView` | GET, POST |
| 10 | `/orders/<int:pk>/` | `orders:order_detail` | `OrderDetailView` | GET |
| 11 | `/admin/` | — | админка Django | GET, POST |

## Структура

```
pz9-10/
├── manage.py
├── requirements.txt
├── shop/                 # настройки, корневые URL
├── core/                 # главная, статистика
├── catalog/              # категории, товары, фильтры, формы
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── management/commands/seed_demo.py
├── orders/               # покупатели, заказы, позиции
├── templates/            # HTML-шаблоны
├── static/               # CSS
└── docs/                 # ER-диаграмма, скриншоты, шаблон отчёта
```

## Запуск

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

- сайт: <http://127.0.0.1:8000/>
- админка: <http://127.0.0.1:8000/admin/>

## Проверка

```powershell
python manage.py check
python manage.py test
```

11 тестов: модели, фильтрация, валидация формы, оформление заказа,
списание остатка, повторное использование покупателя, карточка заказа.

## Скриншоты

- `docs/screenshots/01_home.png` — главная;
- `02_catalog.png`, `03_catalog_filter.png`, `04_catalog_empty.png` — каталог;
- `05_product_detail.png` — карточка товара;
- `06_order_form.png`, `07_order_form_errors.png` — форма заказа;
- `08_orders.png` — список заказов;
- `09_stats.png` — статистика;
- `10_admin_login.png`–`15_admin_order_edit.png` — админ-панель.

## ER-диаграмма

![ER-диаграмма](docs/er_diagram.png)
