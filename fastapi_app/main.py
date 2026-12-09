# -*- coding: utf-8 -*-
"""تطبيق FastAPI: مكتبة كتب بسيطة بـ CRUD كامل و docs جاهزة.

شغّله بـ:
    uvicorn fastapi_app.main:app --reload --port 8000
وبعدين افتح http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status

from . import store
from .auth import require_api_key
from .schemas import BookIn, BookOut, BookPage, BookPatch, StatsOut

DESCRIPTION = """
مكتبة كتب صغيرة: قراءة مفتوحة للكل، وكتابة بمفتاح `X-API-Key`.

- نفس الـ API متعمول مرتين في المشروع: مرة بـ FastAPI ومرة بـ Django.
- جرّب من الصفحة دي على طول: **Try it out** تحت أي endpoint.
- المفتاح الافتراضي للتجربة: `dev-key-123` (غيّره بمتغير البيئة `LIBRARY_API_KEY`).
"""


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    store.init_db()
    yield


app = FastAPI(
    title="مكتبة الكتب — FastAPI",
    description=DESCRIPTION,
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "قراءة", "description": "مفتوحة للكل، مش محتاجة مفتاح."},
        {"name": "كتابة", "description": "محتاجة الهيدر X-API-Key."},
    ],
)

WriteAuth = Annotated[None, Depends(require_api_key)]


@app.get("/health", tags=["قراءة"], summary="هل السيرفر شغال؟")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/books", response_model=BookPage, tags=["قراءة"], summary="كل الكتب مع بحث وصفحات")
def list_books(
    limit: Annotated[int, Query(ge=1, le=100, description="عدد النتايج")] = 10,
    offset: Annotated[int, Query(ge=0, description="من كام")] = 0,
    q: Annotated[str | None, Query(description="بحث في العنوان أو المؤلف")] = None,
) -> BookPage:
    total, items = store.list_books(limit=limit, offset=offset, q=q)
    return BookPage(total=total, limit=limit, offset=offset, items=[BookOut(**i) for i in items])


@app.get("/api/books/{book_id}", response_model=BookOut, tags=["قراءة"], summary="كتاب واحد")
def get_book(book_id: int) -> BookOut:
    book = store.get_book(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail=f"مفيش كتاب برقم {book_id}")
    return BookOut(**book)


@app.post(
    "/api/books",
    response_model=BookOut,
    status_code=status.HTTP_201_CREATED,
    tags=["كتابة"],
    summary="ضيف كتاب",
)
def create_book(payload: BookIn, _: WriteAuth) -> BookOut:
    return BookOut(**store.create_book(payload.title, payload.author, payload.year, payload.tags))


@app.patch("/api/books/{book_id}", response_model=BookOut, tags=["كتابة"], summary="عدّل كتاب")
def patch_book(book_id: int, payload: BookPatch, _: WriteAuth) -> BookOut:
    fields = payload.model_dump(exclude_unset=True)
    book = store.update_book(book_id, fields)
    if book is None:
        raise HTTPException(status_code=404, detail=f"مفيش كتاب برقم {book_id}")
    return BookOut(**book)


@app.delete(
    "/api/books/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["كتابة"],
    summary="احذف كتاب",
)
def delete_book(book_id: int, _: WriteAuth) -> None:
    if not store.delete_book(book_id):
        raise HTTPException(status_code=404, detail=f"مفيش كتاب برقم {book_id}")


@app.get("/api/stats", response_model=StatsOut, tags=["قراءة"], summary="أرقام المكتبة")
def stats() -> StatsOut:
    return StatsOut(**store.stats())
