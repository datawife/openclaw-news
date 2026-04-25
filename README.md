# OpenClaw News Bot

Local-first scaffold for a text-only OpenClaw news collection tool.

## Current state

This first implementation pass provides:

- a local SQLite-backed settings store
- seeded sources, languages, keywords, and a default Markdown template
- a desktop GUI scaffold for managing sources, languages, keywords, and templates
- keyword filtering and time-window helpers
- a simple local extractive summarizer placeholder
- Markdown export helpers
- feed discovery, feed parsing, and a manual collection pipeline

This second pass adds the first real collection layer, but it still has limits:

- it works best with sites that expose RSS or Atom feeds
- article text extraction is intentionally lightweight
- some sources will need custom adapters or better feed handling later

## Run

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
sudo apt install python3-tk
openclaw-news
```

On Ubuntu, the current GUI scaffold uses the standard `tkinter` package, which
is commonly provided by `python3-tk`.

## Headless smoke test

```bash
PYTHONPATH=src python3 -m openclaw_news.app --headless-sample-export
```

This writes a sample Markdown report to `./sample_export.md`.

## Manual collection

```bash
PYTHONPATH=src python3 -m openclaw_news.app --collect --window-hours 24 --output ./report.md
```

This runs the local collector, stores fetched articles in SQLite, and writes a
Markdown report to the chosen path.
