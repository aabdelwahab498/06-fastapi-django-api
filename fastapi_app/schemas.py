# -*- coding: utf-8 -*-
"""موديلات Pydantic: العقد بين الـ API والعالم بره."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class BookIn(BaseModel):
    """اللي العميل بيبعته لما يضيف كتاب."""

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "title": "تعلم Django",
            "author": "أحمد عبد الوهاب",
            "year": 2026,
            "tags": ["django", "backend"],
        }
    })

    title: str = Field(min_length=1, max_length=200, description="عنوان الكتاب")
    author: str = Field(min_length=1, max_length=120, description="اسم المؤلف")
    year: int = Field(ge=1000, le=2100, description="سنة النشر")
    tags: list[str] = Field(default_factory=list, description="كلمات مفتاحية")


class BookPatch(BaseModel):
    """تعديل جزئي: كل حاجة اختيارية."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=120)
    year: int | None = Field(default=None, ge=1000, le=2100)
    tags: list[str] | None = None


class BookOut(BaseModel):
    """اللي الـ API بيرجّعه."""

    id: int
    title: str
    author: str
    year: int
    tags: list[str]
    created_at: str


class BookPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[BookOut]


class StatsOut(BaseModel):
    total: int
    authors: int
    oldest_year: int | None
    newest_year: int | None
