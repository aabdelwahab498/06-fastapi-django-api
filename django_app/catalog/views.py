# -*- coding: utf-8 -*-
"""الـ views: كل دالة بتاخد request وبترجّع JsonResponse.

في Django مفيش docs أوتوماتيك زي FastAPI، فبنكتب index بيشرح الـ endpoints
وبنحط الشرح الكامل في docs/api.md.
"""

from __future__ import annotations

import json
from functools import wraps
from typing import Any, Callable

from django.conf import settings
from django.db.models import Count, Max, Min, QuerySet
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Book

View = Callable[..., JsonResponse]


def api_key_required(view: View) -> View:
    """الكتابة محتاجة الهيدر X-API-Key، نفس فكرة الـ dependency في FastAPI."""

    @wraps(view)
    def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:
        if request.headers.get("X-API-Key") != settings.LIBRARY_API_KEY:
            return json_response({"detail": "مفتاح API غلط أو ناقص. ابعت X-API-Key."}, 401)
        return view(request, *args, **kwargs)

    return wrapper


def json_response(data: object, status: int = 200) -> JsonResponse:
    """رد JSON بالعربي زي ما هو مش \\u0623... (نفس سلوك FastAPI)."""
    return JsonResponse(data, status=status, json_dumps_params={"ensure_ascii": False})


def error(message: str, status: int = 400) -> JsonResponse:
    return json_response({"detail": message}, status)


def parse_int(raw: str | None, default: int, name: str, low: int, high: int) -> int:
    """تحقق يدوي من الأرقام (FastAPI بيعمله بـ Query(ge=..., le=...))."""
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name} لازم يكون رقم صحيح") from None
    if not low <= value <= high:
        raise ValueError(f"{name} لازم يكون بين {low} و {high}")
    return value


@require_http_methods(["GET"])
def index(request: HttpRequest) -> JsonResponse:
    """فهرس بسيط يشرح الـ endpoints (بديل docs في Django)."""
    return json_response(
        {
            "name": "مكتبة الكتب — Django",
            "endpoints": {
                "GET /health": "هل السيرفر شغال",
                "GET /api/books?limit=&offset=&q=": "قائمة الكتب",
                "GET /api/books/<id>": "كتاب واحد",
                "POST /api/books": "إضافة كتاب (X-API-Key)",
                "PATCH /api/books/<id>": "تعديل كتاب (X-API-Key)",
                "DELETE /api/books/<id>": "حذف كتاب (X-API-Key)",
                "GET /api/stats": "أرقام المكتبة",
            },
        }
    )


@require_http_methods(["GET"])
def health(request: HttpRequest) -> JsonResponse:
    return json_response({"status": "ok"})


@require_http_methods(["GET"])
def book_list(request: HttpRequest) -> JsonResponse:
    try:
        limit = parse_int(request.GET.get("limit"), 10, "limit", 1, 100)
        offset = parse_int(request.GET.get("offset"), 0, "offset", 0, 1_000_000)
    except ValueError as exc:
        return error(str(exc))

    books: QuerySet[Book] = Book.objects.all()
    q = request.GET.get("q")
    if q:
        books = books.filter(title__icontains=q) | books.filter(author__icontains=q)
    total = books.count()
    page = books[offset : offset + limit]
    return json_response(
        {
            "total": total,
            "limit": limit,
            "offset": offset,
            "items": [book.to_dict() for book in page],
        }
    )


@require_http_methods(["GET"])
def book_detail(request: HttpRequest, book_id: int) -> JsonResponse:
    book = Book.objects.filter(pk=book_id).first()
    if book is None:
        return error(f"مفيش كتاب برقم {book_id}", 404)
    return json_response(book.to_dict())


def read_payload(request: HttpRequest) -> dict[str, Any]:
    try:
        payload = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        raise ValueError("الجسم مش JSON سليم") from None
    if not isinstance(payload, dict):
        raise ValueError("الجسم لازم يكون object")
    return payload


def validate_book(payload: dict[str, Any], partial: bool = False) -> dict[str, Any]:
    """تحقق يدوي: في FastAPI بيعمله Pydantic، وهنا بنكتبه بنفسنا."""
    cleaned: dict[str, Any] = {}
    for field, max_len in (("title", 200), ("author", 120)):
        if field in payload:
            value = payload[field]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} لازم يكون نص مش فاضي")
            if len(value) > max_len:
                raise ValueError(f"{field} أطول من {max_len} حرف")
            cleaned[field] = value.strip()
        elif not partial:
            raise ValueError(f"{field} مطلوب")
    if "year" in payload:
        year = payload["year"]
        if not isinstance(year, int) or not 1000 <= year <= 2100:
            raise ValueError("year لازم يكون رقم بين 1000 و2100")
        cleaned["year"] = year
    elif not partial:
        raise ValueError("year مطلوب")
    if "tags" in payload:
        tags = payload["tags"]
        if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
            raise ValueError("tags لازم تكون list من نصوص")
        cleaned["tags"] = ",".join(tags)
    return cleaned


@api_key_required
def book_create(request: HttpRequest) -> JsonResponse:
    try:
        payload = read_payload(request)
        cleaned = validate_book(payload)
    except ValueError as exc:
        return error(str(exc))
    book = Book.objects.create(**cleaned)
    return json_response(book.to_dict(), 201)


@api_key_required
def book_update(request: HttpRequest, book_id: int) -> JsonResponse:
    book = Book.objects.filter(pk=book_id).first()
    if book is None:
        return error(f"مفيش كتاب برقم {book_id}", 404)
    try:
        payload = read_payload(request)
        cleaned = validate_book(payload, partial=True)
    except ValueError as exc:
        return error(str(exc))
    for field, value in cleaned.items():
        setattr(book, field, value)
    book.save()
    return json_response(book.to_dict())


@api_key_required
def book_delete(request: HttpRequest, book_id: int) -> JsonResponse:
    deleted, _ = Book.objects.filter(pk=book_id).delete()
    if not deleted:
        return error(f"مفيش كتاب برقم {book_id}", 404)
    return json_response({}, 204)


@require_http_methods(["GET"])
def stats(request: HttpRequest) -> JsonResponse:
    aggregate = Book.objects.aggregate(
        total=Count("id"),
        authors=Count("author", distinct=True),
        oldest=Min("year"),
        newest=Max("year"),
    )
    return json_response(
        {
            "total": aggregate["total"],
            "authors": aggregate["authors"],
            "oldest_year": aggregate["oldest"],
            "newest_year": aggregate["newest"],
        }
    )


# ---------- موزّعات: نفس المسار، والفرق في الطريقة ----------
# في FastAPI كل طريقة ليها decorator فوق نفس المسار. في Django المسار
# بيروح لدالة واحدة، وهي اللي تقرر تروح فين حسب request.method.


@csrf_exempt
def books_collection(request: HttpRequest) -> JsonResponse:
    if request.method == "GET":
        return book_list(request)
    if request.method == "POST":
        return book_create(request)
    return error("الطريقة دي مش مدعومة على المسار ده", 405)


@csrf_exempt
def book_item(request: HttpRequest, book_id: int) -> JsonResponse:
    if request.method == "GET":
        return book_detail(request, book_id)
    if request.method in ("PATCH", "PUT"):
        return book_update(request, book_id)
    if request.method == "DELETE":
        return book_delete(request, book_id)
    return error("الطريقة دي مش مدعومة على المسار ده", 405)
