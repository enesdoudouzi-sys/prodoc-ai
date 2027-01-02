"""SQLite storage for extracted document metadata. Original uploads are never stored."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from app.models.dokument import DokumentErgebnis


def _database_path() -> Path:
    configured = os.getenv("PRODOC_DB_PATH", "./data/prodoc.sqlite3")
    path = Path(configured).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(_database_path(), timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_storage() -> None:
    with _connect() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                payload TEXT NOT NULL
            )"""
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS ix_documents_created_at ON documents(created_at DESC)"
        )


def save_document(document: DokumentErgebnis) -> None:
    with _connect() as connection:
        connection.execute(
            "INSERT OR REPLACE INTO documents (id, created_at, payload) VALUES (?, ?, ?)",
            (document.id, document.created_at, document.model_dump_json()),
        )


def list_documents() -> list[DokumentErgebnis]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT payload FROM documents ORDER BY created_at DESC, rowid DESC"
        ).fetchall()
    return [DokumentErgebnis.model_validate_json(row["payload"]) for row in rows]


def delete_documents() -> None:
    with _connect() as connection:
        connection.execute("DELETE FROM documents")

