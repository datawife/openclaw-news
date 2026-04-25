"""Static defaults for the first implementation pass."""

from __future__ import annotations

from pathlib import Path

APP_NAME = "OpenClaw News Bot"
DEFAULT_DB_PATH = Path.home() / ".local" / "share" / "openclaw_news_bot" / "app.db"
DEFAULT_EXPORT_DIR = Path.home() / ".local" / "share" / "openclaw_news_bot" / "exports"

DEFAULT_LANGUAGES = [
    ("en", "English", ""),
    ("fr", "French", ""),
    ("zh-Hans", "Mandarin Chinese", "Simplified"),
    ("zh-Hant", "Mandarin Chinese", "Traditional"),
    ("es", "Spanish", ""),
    ("yue-Hant", "Cantonese", "Traditional"),
    ("de", "German", ""),
    ("tr", "Turkish", ""),
    ("ja", "Japanese", ""),
    ("he", "Hebrew", ""),
    ("ar", "Arabic", ""),
    ("ko", "Korean", ""),
]

DEFAULT_KEYWORDS = [
    "OpenClaw",
    "Open Claw",
    "Peter Steinberger Founder",
    "Peter Steinberger Foundation",
]

DEFAULT_SOURCES = [
    ("Associated Press", "https://apnews.com", "", "en", 1),
    ("Reuters", "https://www.reuters.com", "", "en", 1),
    ("Agence France-Presse", "https://www.afp.com", "", "fr", 1),
    ("BBC News", "https://www.bbc.com/news", "", "en", 1),
    ("The Guardian", "https://www.theguardian.com", "", "en", 1),
    ("France24", "https://www.france24.com/", "", "fr", 1),
    ("Al Jazeera", "https://www.aljazeera.com", "", "ar", 1),
    ("Deutsche Welle", "https://www.dw.com", "", "de", 1),
    ("Xinhua News Agency", "https://www.xinhuanet.com", "", "zh-Hans", 1),
    ("Kyodo News", "https://english.kyodonews.net", "", "ja", 1),
    ("ANSA", "https://www.ansa.it", "", "it", 1),
    ("EFE", "https://efe.com", "", "es", 1),
    ("MIT Technology Review", "https://www.technologyreview.com", "", "en", 1),
    ("Wired", "https://www.wired.com", "", "en", 1),
    ("TechCrunch", "https://techcrunch.com", "", "en", 1),
    ("The Verge", "https://www.theverge.com", "", "en", 1),
    ("VentureBeat AI", "https://venturebeat.com/ai/", "", "en", 1),
    ("Ars Technica", "https://arstechnica.com", "", "en", 1),
    ("Engadget", "https://www.engadget.com", "", "en", 1),
    ("Reuters Technology", "https://www.reuters.com/technology", "", "en", 1),
    ("Bloomberg Technology", "https://www.bloomberg.com/technology", "", "en", 1),
    ("AI News", "https://www.ai-news.com", "", "en", 1),
    ("Synced", "https://syncedreview.com", "", "en", 1),
    ("The Next Web", "https://thenextweb.com", "", "en", 1),
    ("Scout", "https://scout.eto.tech/", "", "en", 1),
]

DEFAULT_TEMPLATE_NAME = "default_markdown"
DEFAULT_TEMPLATE_BODY = """# OpenClaw News Report

Generated: {{ generated_at }}
Window: last {{ window_hours }} hours

{% if items %}
{% for item in items %}
## {{ item.title }}

- Source: {{ item.source_name }}
- Access point: {{ item.access_point }}
- Published: {{ item.published_at }}

{{ item.summary }}

{% endfor %}
{% else %}
No matching items were collected in this run.
{% endif %}
"""
