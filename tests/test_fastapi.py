# -*- coding: utf-8 -*-
"""اختبارات نسخة FastAPI: نفس السيناريوهات اللي في اختبارات Django."""

from __future__ import annotations

from fastapi.testclient import TestClient

KEY = {"X-API-Key": "dev-key-123"}


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_is_seeded(client: TestClient) -> None:
    body = client.get("/api/books").json()
    assert body["total"] == 3
    assert body["items"][0]["tags"] == ["python", "تعليم"]


def test_search_and_pagination(client: TestClient) -> None:
    body = client.get("/api/books", params={"q": "clean"}).json()
    assert body["total"] == 1

    body = client.get("/api/books", params={"limit": 2, "offset": 2}).json()
    assert len(body["items"]) == 1


def test_bad_limit_is_422(client: TestClient) -> None:
    assert client.get("/api/books", params={"limit": 0}).status_code == 422
    assert client.get("/api/books", params={"limit": "abc"}).status_code == 422


def test_detail_404(client: TestClient) -> None:
    response = client.get("/api/books/999")
    assert response.status_code == 404
    assert "999" in response.json()["detail"]


def test_create_requires_key(client: TestClient) -> None:
    response = client.post("/api/books", json={"title": "x", "author": "y", "year": 2020})
    assert response.status_code == 401


def test_create_ok(client: TestClient) -> None:
    response = client.post(
        "/api/books",
        json={"title": "كتاب جديد", "author": "سارة", "year": 2024, "tags": ["a"]},
        headers=KEY,
    )
    assert response.status_code == 201
    assert response.json()["title"] == "كتاب جديد"
    assert client.get("/api/books").json()["total"] == 4


def test_create_validation_422(client: TestClient) -> None:
    response = client.post(
        "/api/books", json={"title": "", "author": "سارة", "year": 3000}, headers=KEY
    )
    assert response.status_code == 422


def test_patch_updates_only_sent_fields(client: TestClient) -> None:
    response = client.patch("/api/books/1", json={"year": 2025}, headers=KEY)
    assert response.status_code == 200
    assert response.json()["year"] == 2025
    assert response.json()["title"] == "أساسيات بايثون"


def test_delete(client: TestClient) -> None:
    assert client.delete("/api/books/1", headers=KEY).status_code == 204
    assert client.get("/api/books/1").status_code == 404


def test_stats(client: TestClient) -> None:
    body = client.get("/api/stats").json()
    assert body["total"] == 3
    assert body["newest_year"] == 2026


def test_openapi_and_docs(client: TestClient) -> None:
    schema = client.get("/openapi.json").json()
    assert "/api/books" in schema["paths"]
    assert schema["info"]["title"] == "مكتبة الكتب — FastAPI"
    assert client.get("/docs").status_code == 200
