# -*- coding: utf-8 -*-
"""موديل الكتاب: هنا الـ ORM بيعمل الجدول لوحده من الكلاس."""

from __future__ import annotations

from django.db import models


class Book(models.Model):
    title = models.CharField("العنوان", max_length=200)
    author = models.CharField("المؤلف", max_length=120)
    year = models.IntegerField("سنة النشر")
    tags = models.CharField("كلمات مفتاحية", max_length=300, blank=True, default="")
    created_at = models.DateTimeField("تاريخ الإضافة", auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "كتاب"
        verbose_name_plural = "كتب"

    def tag_list(self) -> list[str]:
        return [tag for tag in self.tags.split(",") if tag]

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "tags": self.tag_list(),
            "created_at": self.created_at.isoformat(timespec="seconds"),
        }

    def __str__(self) -> str:
        return f"{self.title} — {self.author}"
