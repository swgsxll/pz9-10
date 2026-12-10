from django import forms

from catalog.models import Product


class OrderCreateForm(forms.Form):
    """Форма оформления заказа (ПЗ №9-10, часть 3).

    Покупатель вводится вручную; если email уже есть в БД, заказ
    привяжется к существующему покупателю (Customer 1:N Order).
    """

    full_name = forms.CharField(
        label='ФИО покупателя',
        max_length=150,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Иванов Иван Иванович'}
        ),
    )
    email = forms.EmailField(
        label='Электронная почта',
        widget=forms.EmailInput(
            attrs={'class': 'form-control', 'placeholder': 'ivanov@example.ru'}
        ),
    )
    phone = forms.CharField(
        label='Телефон',
        max_length=25,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': '+7 (999) 123-45-67'}
        ),
    )
    address = forms.CharField(
        label='Адрес доставки',
        widget=forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'г. Абакан, ул. Пушкина, д. 10',
            }
        ),
    )
    product = forms.ModelChoiceField(
        label='Выберите товар',
        queryset=Product.objects.filter(is_active=True, stock__gt=0),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    quantity = forms.IntegerField(
        label='Количество, шт.',
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
    )

    def clean_email(self):
        """Приводим email к нижнему регистру — так работает поиск покупателя."""
        return (self.cleaned_data.get('email') or '').lower()

    def clean(self):
        """Кросс-полевая проверка: количество не больше остатка."""
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        quantity = cleaned_data.get('quantity')

        if product and quantity and quantity > product.stock:
            self.add_error(
                'quantity',
                f'Недостаточно товара на складе. Доступно максимум: {product.stock} шт.',
            )
        return cleaned_data
