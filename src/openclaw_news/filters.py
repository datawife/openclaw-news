"""Filtering helpers for the local text pipeline."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from .models import Article


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def text_matches_keywords(text: str, keywords: list[str]) -> bool:
    haystack = normalize_whitespace(text).casefold()
    for keyword in keywords:
        needle = normalize_whitespace(keyword).casefold()
        if needle and needle in haystack:
            return True
    return False


def article_matches(article: Article, keywords: list[str]) -> bool:
    combined = " ".join([article.title, article.body_text, article.source_name])
    return text_matches_keywords(combined, keywords)


def within_time_window(
    published_at: datetime,
    hours: int,
    now: datetime | None = None,
) -> bool:
    if now is None:
        now = datetime.now(timezone.utc)
    if published_at.tzinfo is None:
        published_at = published_at.replace(tzinfo=timezone.utc)
    return published_at >= (now - timedelta(hours=hours))
