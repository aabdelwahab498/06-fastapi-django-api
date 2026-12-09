# -*- coding: utf-8 -*-
"""أمر إدارة: python manage.py seed_books — بيملا الداتابيز بكتب تجربة."""

from __future__ import annotations

from typing import Any

from django.core.management.base import BaseCommand

from catalog.models import Book

SEED = [
    ("أساسيات بايثون", "أحمد عبد الوهاب", 2026, "python,تعليم"),
    ("Clean Code", "Robert C. Martin", 2008, "برمجة,جودة"),
    ("The Pragmatic Programmer", "Andrew Hunt", 1999, "برمجة,مهنة"),
]


class Command(BaseCommand):
    help = "بيضيف كتب تجربة لو الداتابيز فاضية"

    def handle(self, *args: Any, **options: Any) -> None:
        if Book.objects.exists():
            self.stdout.write("الداتابيز فيها كتب بالفعل، مش هضيف حاجة")
            return
        for title, author, year, tags in SEED:
            Book.objects.create(title=title, author=author, year=year, tags=tags)
        self.stdout.write(self.style.SUCCESS(f"اتضاف {len(SEED)} كتب"))
