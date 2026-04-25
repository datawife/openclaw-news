"""Feed discovery, parsing, and article extraction."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
import re
from typing import Callable
from urllib.parse import urljoin
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from .filters import normalize_whitespace, within_time_window
from .models import Article, Source

FetchText = Callable[[str], str]
USER_AGENT = "OpenClawNewsBot/0.2 (+local-collector)"


@dataclass(slots=True)
class CollectionOutcome:
    articles: list[Article]
    discovered_feed_url: str


class FeedDiscoveryParser(HTMLParser):
    def __init__(self, base_url: str) -> None:
        super().__init__()
        self.base_url = base_url
        self.feed_urls: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "link":
            return
        attributes = {name.lower(): value or "" for name, value in attrs}
        rel = attributes.get("rel", "").lower()
        mime_type = attributes.get("type", "").lower()
        href = attributes.get("href", "").strip()
        if "alternate" not in rel or not href:
            return
        if mime_type in {"application/rss+xml", "application/atom+xml", "application/xml", "text/xml"}:
            self.feed_urls.append(urljoin(self.base_url, href))


class ArticleTextParser(HTMLParser):
    IGNORED_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "header"}

    def __init__(self) -> None:
        super().__init__()
        self._ignored_depth = 0
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in self.IGNORED_TAGS:
            self._ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self.IGNORED_TAGS and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._ignored_depth:
            return
        text = normalize_whitespace(data)
        if text:
            self._chunks.append(text)

    def text(self) -> str:
        return normalize_whitespace(" ".join(self._chunks))


def fetch_text(url: str, timeout: int = 8) -> str:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        body = response.read()
    return body.decode(charset, errors="replace")


def discover_feed_url(homepage_url: str, homepage_html: str) -> str:
    parser = FeedDiscoveryParser(homepage_url)
    parser.feed(homepage_html)
    return parser.feed_urls[0] if parser.feed_urls else ""


def extract_article_text(article_html: str) -> str:
    parser = ArticleTextParser()
    parser.feed(article_html)
    return parser.text()


def parse_feed_items(feed_xml: str, source_name: str, language_code: str) -> list[Article]:
    root = ET.fromstring(feed_xml)
    tag = _strip_namespace(root.tag)
    if tag == "rss":
        return _parse_rss_feed(root, source_name, language_code)
    if tag == "feed":
        return _parse_atom_feed(root, source_name, language_code)
    return []


def collect_source(
    source: Source,
    hours: int,
    fetcher: FetchText = fetch_text,
    max_entries: int = 5,
) -> CollectionOutcome:
    feed_url = source.feed_url.strip()
    if not feed_url:
        homepage_html = fetcher(source.homepage_url)
        feed_url = discover_feed_url(source.homepage_url, homepage_html)
    if not feed_url:
        return CollectionOutcome(articles=[], discovered_feed_url="")

    feed_xml = fetcher(feed_url)
    feed_items = parse_feed_items(feed_xml, source.name, source.language_code)

    articles: list[Article] = []
    for feed_item in feed_items[:max_entries]:
        if not within_time_window(feed_item.published_at, hours):
            continue
        body_text = feed_item.body_text
        if feed_item.access_point:
            try:
                article_html = fetcher(feed_item.access_point)
                extracted = extract_article_text(article_html)
                if extracted:
                    body_text = extracted
            except Exception:
                pass
        articles.append(
            Article(
                title=feed_item.title,
                access_point=feed_item.access_point,
                source_name=feed_item.source_name,
                body_text=body_text,
                published_at=feed_item.published_at,
                language_code=feed_item.language_code,
            )
        )
    return CollectionOutcome(articles=articles, discovered_feed_url=feed_url)


def _parse_rss_feed(root: ET.Element, source_name: str, language_code: str) -> list[Article]:
    items: list[Article] = []
    channel = root.find("./channel")
    if channel is None:
        return items
    for item in channel.findall("./item"):
        title = normalize_whitespace(_child_text(item, "title")) or "Untitled item"
        link = normalize_whitespace(_child_text(item, "link"))
        body_text = normalize_whitespace(
            _child_text(item, "description") or _child_text(item, "encoded")
        )
        published = _parse_datetime(
            _child_text(item, "pubDate")
            or _child_text(item, "published")
            or _child_text(item, "updated")
        )
        items.append(
            Article(
                title=title,
                access_point=link or _fallback_access_point(source_name, title),
                source_name=source_name,
                body_text=body_text,
                published_at=published,
                language_code=language_code,
            )
        )
    return items


def _parse_atom_feed(root: ET.Element, source_name: str, language_code: str) -> list[Article]:
    items: list[Article] = []
    namespace = ""
    if root.tag.startswith("{"):
        namespace = root.tag.split("}", 1)[0] + "}"
    for entry in root.findall(f"./{namespace}entry"):
        title = normalize_whitespace(_child_text(entry, f"{namespace}title")) or "Untitled item"
        body_text = normalize_whitespace(
            _child_text(entry, f"{namespace}summary")
            or _child_text(entry, f"{namespace}content")
        )
        published = _parse_datetime(
            _child_text(entry, f"{namespace}published")
            or _child_text(entry, f"{namespace}updated")
        )
        link = ""
        for link_node in entry.findall(f"./{namespace}link"):
            href = (link_node.attrib.get("href") or "").strip()
            rel = (link_node.attrib.get("rel") or "alternate").strip()
            if href and rel == "alternate":
                link = href
                break
            if href and not link:
                link = href
        items.append(
            Article(
                title=title,
                access_point=link or _fallback_access_point(source_name, title),
                source_name=source_name,
                body_text=body_text,
                published_at=published,
                language_code=language_code,
            )
        )
    return items


def _strip_namespace(tag_name: str) -> str:
    return tag_name.rsplit("}", 1)[-1]


def _child_text(node: ET.Element, child_name: str) -> str:
    child = node.find(child_name)
    if child is not None and child.text:
        return child.text

    bare_name = child_name.rsplit("}", 1)[-1]
    for descendant in node:
        if _strip_namespace(descendant.tag) == bare_name and descendant.text:
            return descendant.text
    return ""


def _parse_datetime(raw_value: str) -> datetime:
    value = raw_value.strip()
    if not value:
        return datetime.now(timezone.utc)
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except Exception:
        pass

    cleaned = value.replace("Z", "+00:00")
    if re.match(r".*[+-]\d{2}:\d{2}$", cleaned) or "T" in cleaned:
        try:
            parsed = datetime.fromisoformat(cleaned)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc)
        except ValueError:
            pass

    return datetime.now(timezone.utc)


def _fallback_access_point(source_name: str, title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-") or "item"
    source_slug = re.sub(r"[^a-z0-9]+", "-", source_name.casefold()).strip("-") or "source"
    return f"urn:{source_slug}:{slug}"
