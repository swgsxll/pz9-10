from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('products/', include('catalog.urls')),
    path('orders/', include('orders.urls')),
    path('', include('core.urls')),
]
