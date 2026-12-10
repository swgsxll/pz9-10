from django import forms

from .models import Category, Product


class ProductFilterForm(forms.Form):
    """GET-форма фильтрации каталога (ПЗ №9-10, часть 2).

    Это обычная forms.Form, а не ModelForm: она не сохраняет данные,
    а только валидирует GET-параметры и отдаёт cleaned_data.
    """

    q = forms.CharField(
        label='Поиск по названию',
        required=False,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Введите название...'}
        ),
    )
    category = forms.ModelChoiceField(
        label='Категория',
        queryset=Category.objects.all(),
        required=False,
        empty_label='Все категории',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    min_price = forms.DecimalField(
        label='Цена от, ₽',
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0'}),
    )
    max_price = forms.DecimalField(
        label='Цена до, ₽',
        required=False,
        min_value=0,
        widget=forms.NumberInput(
            attrs={'class': 'form-control', 'placeholder': '100000'}
        ),
    )
    in_stock = forms.BooleanField(
        label='Только в наличии',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
    )


class ProductForm(forms.ModelForm):
    """POST-форма создания/редактирования товара (ПЗ №9-10, часть 3)."""

    class Meta:
        model = Product
        fields = ['category', 'name', 'price', 'stock', 'photo', 'description', 'is_active']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'photo': forms.URLInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'name': 'Название товара',
            'price': 'Цена, ₽',
            'stock': 'Остаток на складе, шт.',
            'photo': 'Ссылка на фото',
            'description': 'Описание',
            'is_active': 'Показывать в каталоге',
        }

    def clean_price(self):
        """Кастомная валидация поля: цена должна быть строго больше нуля."""
        price = self.cleaned_data.get('price')
        if price is not None and price <= 0:
            raise forms.ValidationError('Цена товара должна быть строго больше 0 ₽.')
        return price

    def clean_name(self):
        """Убираем лишние пробелы; уникальность проверяет БД."""
        name = (self.cleaned_data.get('name') or '').strip()
        if len(name) < 2:
            raise forms.ValidationError('Название должно содержать минимум 2 символа.')
        return name
