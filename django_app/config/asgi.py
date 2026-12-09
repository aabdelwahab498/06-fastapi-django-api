# -*- coding: utf-8 -*-
"""نقطة الدخول لأي سيرفر ASGI (daphne/uvicorn)."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_asgi_application()
