"""ASGI-конфигурация проекта shop (для async-серверов вроде uvicorn/daphne)."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shop.settings')

application = get_asgi_application()
