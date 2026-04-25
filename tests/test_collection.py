from __future__ import annotations

from datetime import datetime, timezone
from email.utils import format_datetime
import unittest

from openclaw_news.collection import (
    collect_source,
    discover_feed_url,
    extract_article_text,
    parse_feed_items,
)
from openclaw_news.models import Source


HOMEPAGE_HTML = """
<html>
  <head>
    <link rel="alternate" type="application/rss+xml" href="/feed.xml" />
  </head>
  <body></body>
</html>
"""

ARTICLE_HTML = """
<html>
  <body>
    <article>
      <p>OpenClaw reaches a new milestone.</p>
      <p>The article body gives more detail.</p>
    </article>
  </body>
</html>
"""


class CollectionTests(unittest.TestCase):
    @staticmethod
    def _rss_xml() -> str:
        published = format_datetime(datetime.now(timezone.utc))
        return f"""
<rss version="2.0">
  <channel>
    <title>Example Feed</title>
    <item>
      <title>OpenClaw launch update</title>
      <link>https://example.com/articles/openclaw</link>
      <description>OpenClaw reaches a new milestone.</description>
      <pubDate>{published}</pubDate>
    </item>
  </channel>
</rss>
"""

    def test_feed_discovery(self) -> None:
        self.assertEqual(
            discover_feed_url("https://example.com", HOMEPAGE_HTML),
            "https://example.com/feed.xml",
        )

    def test_article_text_extraction(self) -> None:
        text = extract_article_text(ARTICLE_HTML)
        self.assertIn("OpenClaw reaches a new milestone.", text)
        self.assertIn("The article body gives more detail.", text)

    def test_parse_feed_items(self) -> None:
        items = parse_feed_items(self._rss_xml(), "Example", "en")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "OpenClaw launch update")

    def test_collect_source_with_fake_fetcher(self) -> None:
        source = Source(
            id=1,
            name="Example",
            homepage_url="https://example.com",
            feed_url="",
            language_code="en",
            enabled=True,
        )

        pages = {
            "https://example.com": HOMEPAGE_HTML,
            "https://example.com/feed.xml": self._rss_xml(),
            "https://example.com/articles/openclaw": ARTICLE_HTML,
        }

        def fake_fetch(url: str) -> str:
            return pages[url]

        outcome = collect_source(source=source, hours=72, fetcher=fake_fetch)
        self.assertEqual(outcome.discovered_feed_url, "https://example.com/feed.xml")
        self.assertEqual(len(outcome.articles), 1)
        self.assertEqual(outcome.articles[0].source_name, "Example")
        self.assertTrue(outcome.articles[0].published_at <= datetime.now(timezone.utc))


if __name__ == "__main__":
    unittest.main()
