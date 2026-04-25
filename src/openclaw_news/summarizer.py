"""Very small local summarization placeholder.

This is intentionally lightweight so the first scaffold stays dependency-free.
"""

from __future__ import annotations

import re


def summarize_text(text: str, max_sentences: int = 2) -> str:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return "No summary available."

    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    picked = [sentence.strip() for sentence in sentences if sentence.strip()][:max_sentences]
    if not picked:
        return cleaned[:280].strip()
    return " ".join(picked)
