"""Core data models used across the scaffold."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Source:
    id: int | None
    name: str
    homepage_url: str
    feed_url: str
    language_code: str
    enabled: bool = True


@dataclass(slots=True)
class Language:
    code: str
    name: str
    script: str


@dataclass(slots=True)
class Template:
    id: int | None
    name: str
    body: str
    is_default: bool = False


@dataclass(slots=True)
class Article:
    title: str
    access_point: str
    source_name: str
    body_text: str
    published_at: datetime
    language_code: str


@dataclass(slots=True)
class SummaryRecord:
    title: str
    access_point: str
    source_name: str
    published_at: str
    summary: str
