# -*- coding: utf-8 -*-
"""طبقة التخزين: SQLite خام، استعلامات parameterized.

ليه SQL خام هنا؟ عشان تشوف اللي بيحصل تحت الـ ORM: الجدول، الاستعلام،
والـ commit. في Django هتشوف نفس الشغل بالـ ORM وتقارن.
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(os.environ.get("LIBRARY_DB", "data/fastapi.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER NOT NULL,
    tags TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
)
"""

SEED = [
    ("أساسيات بايثون", "أحمد عبد الوهاب", 2026, "python,تعليم"),
    ("Clean Code", "Robert C. Martin", 2008, "برمجة,جودة"),
    ("The Pragmatic Programmer", "Andrew Hunt", 1999, "برمجة,مهنة"),
]


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """اتصال واحد لكل عملية، وبيتقفل لوحده حتى لو حصل خطأ."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(seed: bool = True) -> None:
    with connect() as conn:
        conn.execute(SCHEMA)
        if seed and conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            now = datetime.now(timezone.utc).isoformat(timespec="seconds")
            conn.executemany(
                "INSERT INTO books (title, author, year, tags, created_at) VALUES (?, ?, ?, ?, ?)",
                [(t, a, y, tags, now) for t, a, y, tags in SEED],
            )


def row_to_dict(row: sqlite3.Row) -> dict[str, object]:
    data = dict(row)
    tags = str(data.get("tags") or "")
    data["tags"] = [tag for tag in tags.split(",") if tag]
    return data


def list_books(limit: int, offset: int, q: str | None) -> tuple[int, list[dict[str, object]]]:
    where = ""
    params: list[object] = []
    if q:
        where = "WHERE title LIKE ? OR author LIKE ?"
        params = [f"%{q}%", f"%{q}%"]
    with connect() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM books {where}", params).fetchone()[0]
        rows = conn.execute(
            f"SELECT * FROM books {where} ORDER BY id LIMIT ? OFFSET ?",
            [*params, limit, offset],
        ).fetchall()
    return int(total), [row_to_dict(r) for r in rows]


def get_book(book_id: int) -> dict[str, object] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    return row_to_dict(row) if row else None


def create_book(title: str, author: str, year: int, tags: list[str]) -> dict[str, object]:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO books (title, author, year, tags, created_at) VALUES (?, ?, ?, ?, ?)",
            (title, author, year, ",".join(tags), now),
        )
        book_id = int(cur.lastrowid or 0)
        row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    return row_to_dict(row)


def update_book(book_id: int, fields: dict[str, object]) -> dict[str, object] | None:
    if not fields:
        return get_book(book_id)
    if "tags" in fields and isinstance(fields["tags"], list):
        fields = {**fields, "tags": ",".join(str(t) for t in fields["tags"])}
    columns = ", ".join(f"{name} = ?" for name in fields)
    values = [*fields.values(), book_id]
    with connect() as conn:
        cur = conn.execute(f"UPDATE books SET {columns} WHERE id = ?", values)
        if cur.rowcount == 0:
            return None
        row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    return row_to_dict(row)


def delete_book(book_id: int) -> bool:
    with connect() as conn:
        cur = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        return cur.rowcount > 0


def stats() -> dict[str, object]:
    with connect() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS total, COUNT(DISTINCT author) AS authors,"
            " MIN(year) AS oldest, MAX(year) AS newest FROM books"
        ).fetchone()
    return {
        "total": row["total"],
        "authors": row["authors"],
        "oldest_year": row["oldest"],
        "newest_year": row["newest"],
    }
