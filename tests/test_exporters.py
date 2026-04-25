from __future__ import annotations

import unittest

from openclaw_news.exporters import render_markdown
from openclaw_news.models import SummaryRecord


class ExporterTests(unittest.TestCase):
    def test_markdown_contains_expected_fields(self) -> None:
        report = render_markdown(
            [
                SummaryRecord(
                    title="OpenClaw item",
                    access_point="https://example.com/item",
                    source_name="Example Source",
                    published_at="2026-04-25 00:00:00 UTC",
                    summary="One paragraph summary.",
                )
            ],
            window_hours=48,
        )
        self.assertIn("# OpenClaw News Report", report)
        self.assertIn("## OpenClaw item", report)
        self.assertIn("- Access point: https://example.com/item", report)


if __name__ == "__main__":
    unittest.main()
