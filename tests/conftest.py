# -*- coding: utf-8 -*-
"""تجهيز عميل الاختبار على داتابيز مؤقتة لكل اختبار."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from fastapi_app import store
from fastapi_app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "test.db")
    with TestClient(app) as test_client:
        yield test_client
