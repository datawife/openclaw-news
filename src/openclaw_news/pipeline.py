"""Manual collection pipeline for the first real collector pass."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .collection import FetchText, collect_source
from .exporters import render_markdown
from .filters import article_matches
from .models import SummaryRecord
from .storage import Storage
from .summarizer import summarize_text


@dataclass(slots=True)
class CollectionReport:
    run_id: int
    total_articles: int = 0
    matched_articles: int = 0
    exported_path: Path | None = None
    errors: list[str] = field(default_factory=list)
    items: list[SummaryRecord] = field(default_factory=list)


def run_manual_collection(
    storage: Storage,
    window_hours: int,
    output_path: Path | None = None,
    fetcher: FetchText | None = None,
) -> CollectionReport:
    run_id = storage.start_collection_run(window_hours)
    report = CollectionReport(run_id=run_id)
    keywords = storage.list_keywords()
    sources = [source for source in storage.list_sources() if source.enabled]

    try:
        for source in sources:
            try:
                outcome = collect_source(
                    source=source,
                    hours=window_hours,
                    fetcher=fetcher if fetcher is not None else default_fetcher,
                )
                if outcome.discovered_feed_url and not source.feed_url and source.id is not None:
                    storage.update_source_feed_url(source.id, outcome.discovered_feed_url)
                for article in outcome.articles:
                    report.total_articles += 1
                    matched = article_matches(article, keywords)
                    summary = summarize_text(article.body_text or article.title) if matched else ""
                    storage.save_article(
                        run_id=run_id,
                        source=source,
                        article=article,
                        matched=matched,
                        summary=summary,
                    )
                    if matched:
                        report.matched_articles += 1
                        report.items.append(
                            SummaryRecord(
                                title=article.title,
                                access_point=article.access_point,
                                source_name=article.source_name,
                                published_at=article.published_at.isoformat(),
                                summary=summary,
                            )
                        )
            except Exception as exc:
                report.errors.append(f"{source.name}: {exc}")

        if output_path is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(
                render_markdown(report.items, window_hours=window_hours),
                encoding="utf-8",
            )
            report.exported_path = output_path

        status = "completed_with_errors" if report.errors else "completed"
        note = "; ".join(report.errors[:10])
        storage.finish_collection_run(run_id, status=status, note=note)
        return report
    except Exception as exc:
        storage.finish_collection_run(run_id, status="failed", note=str(exc))
        raise


def default_fetcher(url: str) -> str:
    from .collection import fetch_text

    return fetch_text(url)
