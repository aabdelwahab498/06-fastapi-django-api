# -*- coding: utf-8 -*-
"""اختبارات Django: نفس السيناريوهات اللي في اختبارات FastAPI، بأدوات Django."""

from __future__ import annotations

import json

from django.test import TestCase

from .models import Book

KEY = "dev-key-123"


class BooksApiTests(TestCase):
    def setUp(self) -> None:
        Book.objects.create(title="كتاب أول", author="أحمد", year=2026, tags="python")

    def test_health(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_list_books(self) -> None:
        response = self.client.get("/api/books")
        body = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["total"], 1)
        self.assertEqual(body["items"][0]["tags"], ["python"])

    def test_search_and_pagination(self) -> None:
        Book.objects.create(title="Clean Code", author="Robert", year=2008)
        body = self.client.get("/api/books", {"q": "clean"}).json()
        self.assertEqual(body["total"], 1)

        body = self.client.get("/api/books", {"limit": 1, "offset": 1}).json()
        self.assertEqual(len(body["items"]), 1)

    def test_bad_limit_returns_400(self) -> None:
        response = self.client.get("/api/books", {"limit": "abc"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("limit", response.json()["detail"])

    def test_detail_404(self) -> None:
        self.assertEqual(self.client.get("/api/books/999").status_code, 404)

    def test_create_requires_key(self) -> None:
        response = self.client.post(
            "/api/books",
            data=json.dumps({"title": "x", "author": "y", "year": 2020}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)

    def test_create_ok(self) -> None:
        response = self.client.post(
            "/api/books",
            data=json.dumps({"title": "كتاب جديد", "author": "سارة", "year": 2024, "tags": ["a"]}),
            content_type="application/json",
            HTTP_X_API_KEY=KEY,
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["title"], "كتاب جديد")
        self.assertEqual(Book.objects.count(), 2)

    def test_create_validation_400(self) -> None:
        response = self.client.post(
            "/api/books",
            data=json.dumps({"title": "", "author": "سارة", "year": 2024}),
            content_type="application/json",
            HTTP_X_API_KEY=KEY,
        )
        self.assertEqual(response.status_code, 400)

    def test_patch_updates_fields(self) -> None:
        book = Book.objects.first()
        assert book is not None
        response = self.client.patch(
            f"/api/books/{book.pk}",
            data=json.dumps({"year": 2025}),
            content_type="application/json",
            HTTP_X_API_KEY=KEY,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["year"], 2025)

    def test_delete(self) -> None:
        book = Book.objects.first()
        assert book is not None
        response = self.client.delete(f"/api/books/{book.pk}", HTTP_X_API_KEY=KEY)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(Book.objects.count(), 0)

    def test_stats(self) -> None:
        body = self.client.get("/api/stats").json()
        self.assertEqual(body["total"], 1)
        self.assertEqual(body["newest_year"], 2026)

    def test_index_lists_endpoints(self) -> None:
        body = self.client.get("/").json()
        self.assertIn("endpoints", body)
