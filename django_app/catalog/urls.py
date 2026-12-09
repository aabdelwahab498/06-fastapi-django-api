# -*- coding: utf-8 -*-
"""مسارات الـ API في تطبيق catalog."""

from __future__ import annotations

from django.urls import path

from . import views

urlpatterns = [
    path("", views.index),
    path("health", views.health),
    path("api/books", views.books_collection),
    path("api/books/<int:book_id>", views.book_item),
    path("api/stats", views.stats),
]
