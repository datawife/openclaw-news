from __future__ import annotations

from datetime import datetime, timezone
import unittest

from openclaw_news.filters import article_matches, within_time_window
from openclaw_news.models import Article


class FilterTests(unittest.TestCase):
    def test_article_matches_keyword_in_title(self) -> None:
        article = Article(
            title="OpenClaw expands its roadmap",
            access_point="https://example.com/a",
            source_name="Example",
            body_text="A short article body.",
            published_at=datetime(2026, 4, 25, tzinfo=timezone.utc),
            language_code="en",
        )
        self.assertTrue(article_matches(article, ["OpenClaw"]))

    def test_within_time_window(self) -> None:
        now = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)
        published = datetime(2026, 4, 24, 18, 0, tzinfo=timezone.utc)
        self.assertTrue(within_time_window(published, hours=24, now=now))
        self.assertFalse(within_time_window(published, hours=12, now=now))


if __name__ == "__main__":
    unittest.main()
