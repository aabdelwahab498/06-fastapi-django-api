# -*- coding: utf-8 -*-
"""مسارات المشروع: كل حاجة تحت /api/ بتروح لتطبيق catalog."""

from __future__ import annotations

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("catalog.urls")),
]
