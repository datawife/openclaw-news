from __future__ import annotations

from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
import tempfile
import unittest

from openclaw_news.pipeline import run_manual_collection
from openclaw_news.storage import Storage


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


class PipelineTests(unittest.TestCase):
    def test_manual_collection_writes_markdown_report(self) -> None:
        homepage_html = """
        <html>
          <head>
            <link rel="alternate" type="application/rss+xml" href="/feed.xml" />
          </head>
        </html>
        """
        article_html = """
        <html>
          <body>
            <article>
              <p>OpenClaw reaches a new milestone.</p>
              <p>The article body gives more detail.</p>
            </article>
          </body>
        </html>
        """

        pages = {
            "https://example.com": homepage_html,
            "https://example.com/feed.xml": _rss_xml(),
            "https://example.com/articles/openclaw": article_html,
        }

        def fake_fetch(url: str) -> str:
            return pages[url]

        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "app.db"
            output_path = Path(temp_dir) / "report.md"
            storage = Storage(db_path)
            storage.initialize()

            with storage.connect() as connection:
                connection.execute("DELETE FROM sources")
                connection.execute("DELETE FROM keywords")
                connection.execute("INSERT INTO keywords (term) VALUES ('OpenClaw')")
                connection.execute(
                    """
                    INSERT INTO sources (name, homepage_url, feed_url, language_code, enabled)
                    VALUES (?, ?, ?, ?, 1)
                    """,
                    ("Example", "https://example.com", "", "en"),
                )

            report = run_manual_collection(
                storage=storage,
                window_hours=24,
                output_path=output_path,
                fetcher=fake_fetch,
            )

            self.assertEqual(report.total_articles, 1)
            self.assertEqual(report.matched_articles, 1)
            self.assertTrue(output_path.exists())
            self.assertIn("OpenClaw launch update", output_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
