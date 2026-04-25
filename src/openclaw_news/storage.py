"""SQLite-backed settings and collection storage."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .config import (
    DEFAULT_KEYWORDS,
    DEFAULT_LANGUAGES,
    DEFAULT_SOURCES,
    DEFAULT_TEMPLATE_BODY,
    DEFAULT_TEMPLATE_NAME,
)
from .models import Article, Language, Source, SummaryRecord, Template


class Storage:
    """Simple SQLite storage wrapper."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS languages (
                    code TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    script TEXT NOT NULL DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS keywords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    term TEXT NOT NULL UNIQUE
                );

                CREATE TABLE IF NOT EXISTS sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    homepage_url TEXT NOT NULL,
                    feed_url TEXT NOT NULL DEFAULT '',
                    language_code TEXT NOT NULL,
                    enabled INTEGER NOT NULL DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    body TEXT NOT NULL,
                    is_default INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS collection_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT NOT NULL,
                    finished_at TEXT,
                    window_hours INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    note TEXT NOT NULL DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    source_id INTEGER,
                    source_name TEXT NOT NULL,
                    title TEXT NOT NULL,
                    access_point TEXT NOT NULL UNIQUE,
                    published_at TEXT NOT NULL,
                    language_code TEXT NOT NULL,
                    body_text TEXT NOT NULL DEFAULT '',
                    summary TEXT NOT NULL DEFAULT '',
                    matched INTEGER NOT NULL DEFAULT 0,
                    collected_at TEXT NOT NULL
                );
                """
            )

            if self._table_empty(connection, "languages"):
                connection.executemany(
                    "INSERT INTO languages (code, name, script) VALUES (?, ?, ?)",
                    DEFAULT_LANGUAGES,
                )
            if self._table_empty(connection, "keywords"):
                connection.executemany(
                    "INSERT INTO keywords (term) VALUES (?)",
                    [(item,) for item in DEFAULT_KEYWORDS],
                )
            if self._table_empty(connection, "sources"):
                connection.executemany(
                    """
                    INSERT INTO sources
                    (name, homepage_url, feed_url, language_code, enabled)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    DEFAULT_SOURCES,
                )
            if self._table_empty(connection, "templates"):
                connection.execute(
                    "INSERT INTO templates (name, body, is_default) VALUES (?, ?, 1)",
                    (DEFAULT_TEMPLATE_NAME, DEFAULT_TEMPLATE_BODY),
                )

    def list_languages(self) -> list[Language]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT code, name, script FROM languages ORDER BY name, code"
            ).fetchall()
        return [Language(**dict(row)) for row in rows]

    def add_language(self, code: str, name: str, script: str = "") -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO languages (code, name, script) VALUES (?, ?, ?)",
                (code.strip(), name.strip(), script.strip()),
            )

    def delete_language(self, code: str) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM languages WHERE code = ?", (code,))

    def list_keywords(self) -> list[str]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT term FROM keywords ORDER BY term COLLATE NOCASE"
            ).fetchall()
        return [row["term"] for row in rows]

    def add_keyword(self, term: str) -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO keywords (term) VALUES (?)", (term.strip(),)
            )

    def delete_keyword(self, term: str) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM keywords WHERE term = ?", (term,))

    def list_sources(self) -> list[Source]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT id, name, homepage_url, feed_url, language_code, enabled
                FROM sources
                ORDER BY name COLLATE NOCASE
                """
            ).fetchall()
        return [
            Source(
                id=row["id"],
                name=row["name"],
                homepage_url=row["homepage_url"],
                feed_url=row["feed_url"],
                language_code=row["language_code"],
                enabled=bool(row["enabled"]),
            )
            for row in rows
        ]

    def add_source(
        self,
        name: str,
        homepage_url: str,
        language_code: str,
        feed_url: str = "",
        enabled: bool = True,
    ) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO sources (name, homepage_url, feed_url, language_code, enabled)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name.strip(), homepage_url.strip(), feed_url.strip(), language_code.strip(), int(enabled)),
            )

    def delete_source(self, source_id: int) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM sources WHERE id = ?", (source_id,))

    def update_source_feed_url(self, source_id: int, feed_url: str) -> None:
        with self.connect() as connection:
            connection.execute(
                "UPDATE sources SET feed_url = ? WHERE id = ?",
                (feed_url.strip(), source_id),
            )

    def list_templates(self) -> list[Template]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT id, name, body, is_default
                FROM templates
                ORDER BY is_default DESC, name COLLATE NOCASE
                """
            ).fetchall()
        return [
            Template(
                id=row["id"],
                name=row["name"],
                body=row["body"],
                is_default=bool(row["is_default"]),
            )
            for row in rows
        ]

    def save_template(self, name: str, body: str, is_default: bool = False) -> None:
        with self.connect() as connection:
            if is_default:
                connection.execute("UPDATE templates SET is_default = 0")
            connection.execute(
                """
                INSERT INTO templates (name, body, is_default)
                VALUES (?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    body = excluded.body,
                    is_default = excluded.is_default
                """,
                (name.strip(), body, int(is_default)),
            )

    def default_template(self) -> Template:
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT id, name, body, is_default
                FROM templates
                WHERE is_default = 1
                ORDER BY id ASC
                LIMIT 1
                """
            ).fetchone()
        if row is None:
            return Template(id=None, name=DEFAULT_TEMPLATE_NAME, body=DEFAULT_TEMPLATE_BODY, is_default=True)
        return Template(
            id=row["id"],
            name=row["name"],
            body=row["body"],
            is_default=bool(row["is_default"]),
        )

    def start_collection_run(self, window_hours: int) -> int:
        started_at = _utc_now()
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO collection_runs (started_at, window_hours, status, note)
                VALUES (?, ?, ?, '')
                """,
                (started_at, window_hours, "running"),
            )
            return int(cursor.lastrowid)

    def finish_collection_run(self, run_id: int, status: str, note: str = "") -> None:
        finished_at = _utc_now()
        with self.connect() as connection:
            connection.execute(
                """
                UPDATE collection_runs
                SET finished_at = ?, status = ?, note = ?
                WHERE id = ?
                """,
                (finished_at, status, note, run_id),
            )

    def save_article(
        self,
        run_id: int,
        source: Source,
        article: Article,
        matched: bool,
        summary: str,
    ) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO articles (
                    run_id,
                    source_id,
                    source_name,
                    title,
                    access_point,
                    published_at,
                    language_code,
                    body_text,
                    summary,
                    matched,
                    collected_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(access_point) DO UPDATE SET
                    run_id = excluded.run_id,
                    source_id = excluded.source_id,
                    source_name = excluded.source_name,
                    title = excluded.title,
                    published_at = excluded.published_at,
                    language_code = excluded.language_code,
                    body_text = excluded.body_text,
                    summary = excluded.summary,
                    matched = excluded.matched,
                    collected_at = excluded.collected_at
                """,
                (
                    run_id,
                    source.id,
                    source.name,
                    article.title,
                    article.access_point,
                    article.published_at.isoformat(),
                    article.language_code,
                    article.body_text,
                    summary,
                    int(matched),
                    _utc_now(),
                ),
            )

    def list_recent_matched_summaries(self, limit: int = 100) -> list[SummaryRecord]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT title, access_point, source_name, published_at, summary
                FROM articles
                WHERE matched = 1
                ORDER BY published_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            SummaryRecord(
                title=row["title"],
                access_point=row["access_point"],
                source_name=row["source_name"],
                published_at=row["published_at"],
                summary=row["summary"],
            )
            for row in rows
        ]

    @staticmethod
    def _table_empty(connection: sqlite3.Connection, table_name: str) -> bool:
        row = connection.execute(f"SELECT COUNT(*) AS count FROM {table_name}").fetchone()
        return bool(row["count"] == 0)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
