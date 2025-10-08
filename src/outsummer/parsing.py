from __future__ import annotations

import re
from typing import Iterable, Optional

ID_PATTERN = re.compile(r"\b(0\d{7,8}|100\d{6}|620\d{6})\b")


def find_id_number(texts: Iterable[str]) -> Optional[str]:
    """Return the first ID number that matches the helpdesk pattern."""

    for text in texts:
        if not text:
            continue
        if match := ID_PATTERN.search(text):
            return match.group(0)
    return None


def sanitize_body(body: str) -> str:
    """Collapse whitespace and strip signatures that the summarizer does not need."""

    cleaned = re.sub(r"\s+", " ", body or "").strip()
    # Remove common signature separators
    cleaned = cleaned.replace("-- ", "").replace("Best regards", "")
    return cleaned
