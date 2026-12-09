# -*- coding: utf-8 -*-
"""لوحة الإدارة: ميزة جاهزة في Django من غير سطر كود زيادة."""

from __future__ import annotations

from django.contrib import admin

from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "year")
    search_fields = ("title", "author")
    list_filter = ("year",)
