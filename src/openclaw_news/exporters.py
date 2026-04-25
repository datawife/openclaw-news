"""Markdown export helpers."""

from __future__ import annotations

from datetime import datetime, timezone

from .models import SummaryRecord


def render_markdown(items: list[SummaryRecord], window_hours: int) -> str:
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "# OpenClaw News Report",
        "",
        f"Generated: {generated_at}",
        f"Window: last {window_hours} hours",
        "",
    ]
    if not items:
        lines.append("No matching items were collected in this run.")
        return "\n".join(lines) + "\n"

    for item in items:
        lines.extend(
            [
                f"## {item.title}",
                "",
                f"- Source: {item.source_name}",
                f"- Access point: {item.access_point}",
                f"- Published: {item.published_at}",
                "",
                item.summary,
                "",
            ]
        )
    return "\n".join(lines)
