"""Application entrypoint."""

from __future__ import annotations

import argparse
from pathlib import Path

from .config import DEFAULT_DB_PATH, DEFAULT_EXPORT_DIR
from .exporters import render_markdown
from .models import SummaryRecord
from .pipeline import run_manual_collection
from .storage import Storage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local OpenClaw news tool scaffold")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument(
        "--headless-sample-export",
        action="store_true",
        help="Write a sample Markdown report in the current directory and exit.",
    )
    parser.add_argument(
        "--collect",
        action="store_true",
        help="Run a manual collection pass and write a Markdown report.",
    )
    parser.add_argument(
        "--window-hours",
        type=int,
        default=24,
        choices=(24, 48, 72),
        help="Time window to use when collecting recent items.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional Markdown output path for --collect.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    storage = Storage(args.db_path)
    storage.initialize()

    if args.headless_sample_export:
        sample_path = Path.cwd() / "sample_export.md"
        items = [
            SummaryRecord(
                title="Sample OpenClaw report",
                access_point="https://example.com/openclaw",
                source_name="Example Source",
                published_at="2026-04-25 00:00:00 UTC",
                summary=(
                    "This file confirms the first scaffold is wired correctly. "
                    "Real collection adapters still need to be implemented."
                ),
            )
        ]
        sample_path.write_text(render_markdown(items, window_hours=24), encoding="utf-8")
        print(f"Wrote sample export to {sample_path}")
        return 0

    if args.collect:
        output_path = args.output
        if output_path is None:
            DEFAULT_EXPORT_DIR.mkdir(parents=True, exist_ok=True)
            output_path = DEFAULT_EXPORT_DIR / "openclaw_news_report.md"
        report = run_manual_collection(
            storage=storage,
            window_hours=args.window_hours,
            output_path=output_path,
        )
        print(
            f"Collected {report.total_articles} articles, matched {report.matched_articles}, "
            f"errors {len(report.errors)}."
        )
        print(f"Markdown report: {output_path}")
        return 0

    try:
        from .gui import launch_gui
    except ModuleNotFoundError as exc:
        missing = getattr(exc, "name", "")
        if missing == "tkinter":
            print(
                "The GUI scaffold requires tkinter. On Ubuntu, install it with: "
                "sudo apt install python3-tk"
            )
            return 1
        raise

    launch_gui(storage)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
