# -*- coding: utf-8 -*-
"""المفتاح: القراءة مفتوحة، والكتابة محتاجة X-API-Key."""

from __future__ import annotations

import os
from typing import Annotated

from fastapi import Header, HTTPException, status

API_KEY = os.environ.get("LIBRARY_API_KEY", "dev-key-123")


def require_api_key(x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None) -> None:
    """Dependency بتترفض قبل ما الطلب يوصل للكود بتاعك أصلًا."""
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="مفتاح API غلط أو ناقص. ابعت X-API-Key.",
            headers={"WWW-Authenticate": "ApiKey"},
        )
