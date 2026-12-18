# SignalMine X — PII Redactor
# Local PII pattern detection and redaction

from __future__ import annotations

import re
from re import Pattern
from typing import Any

# ──────────────────────────────────────────────────────────────────────
# Email pattern
# ──────────────────────────────────────────────────────────────────────

_EMAIL_PATTERN: Pattern[str] = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)

# ──────────────────────────────────────────────────────────────────────
# Phone pattern (US/International variants)
# ──────────────────────────────────────────────────────────────────────

_PHONE_PATTERN: Pattern[str] = re.compile(
    r"(?:\+?1\s?)?(?:\(\d{3}\)|\d{3})[\s\-]?\d{3}[\s\-]?\d{4}"
)

# ──────────────────────────────────────────────────────────────────────
# URL pattern with potential personal identifiers
# ──────────────────────────────────────────────────────────────────────

_URL_PATTERN: Pattern[str] = re.compile(
    r"https?://(?:[-\w]+\.)+[\w]+(?:/\S*)?"
)

# ──────────────────────────────────────────────────────────────────────
# Name patterns (configurable — user provides names to redact)
# ──────────────────────────────────────────────────────────────────────

_NAME_PATTERN: Pattern[str] = re.compile(
    r"\b([A-Z][a-z]+)\s+([A-Z][a-z]+)\b"
)

# ──────────────────────────────────────────────────────────────────────
# Redaction result
# ──────────────────────────────────────────────────────────────────────

class PIIRedactionResult:
    """Result of PII redaction on a text segment."""

    def __init__(
        self,
        original: str,
        redacted: str,
        categories: list[str],
        spans: list[tuple[int, int]],
    ):
        self.original = original
        self.redacted = redacted
        self.categories = categories  # e.g. ["email", "phone", "name"]
        self.spans = spans  # List of (start, end) character positions

    def __repr__(self) -> str:
        return f"PIIRedactionResult(categories={self.categories}, spans={self.spans})"


# ──────────────────────────────────────────────────────────────────────
# Redact PII from text
# ──────────────────────────────────────────────────────────────────────

def redact_pii(
    text: str,
    names: list[str] | None = None,
) -> PIIRedactionResult:
    """Redetect and redact PII from a text segment.

    Args:
        text: The text to redact PII from.
        names: Optional list of full names (["First Last", ...]) to treat as PII.
              If provided, these exact name patterns will be redacted.

    Returns:
        PIIRedactionResult with original text, redacted text, categories, and spans.
    """
    categories: list[str] = []
    spans: list[tuple[int, int]] = []
    redacted = text

    # Redact emails
    for m in _EMAIL_PATTERN.finditer(redacted):
        categories.append("email")
        spans.append((m.start(), m.end()))
        redacted = redacted[: m.start()] + "[REDACTED_EMAIL]" + redacted[m.end() :]

    # Redact phone numbers
    for m in _PHONE_PATTERN.finditer(redacted):
        categories.append("phone")
        spans.append((m.start(), m.end()))
        redacted = redacted[: m.start()] + "[REDACTED_PHONE]" + redacted[m.end() :]

    # Redact URLs
    for m in _URL_PATTERN.finditer(redacted):
        categories.append("url")
        spans.append((m.start(), m.end()))
        redacted = redacted[: m.start()] + "[REDACTED_URL]" + redacted[m.end() :]

    # Redact configured names
    if names:
        for name in names:
            # Case-insensitive match of full name
            name_re = re.compile(re.escape(name), re.IGNORECASE)
            for m in name_re.finditer(redacted):
                categories.append("name")
                spans.append((m.start(), m.end()))
                redacted = redacted[: m.start()] + "[REDACTED_NAME]" + redacted[m.end() :]
    else:
        # Default: detect Mr/Mrs/Ms/Dr followed by name, or standalone Name Name
        for m in _NAME_PATTERN.finditer(redacted):
            # Filter out common titles
            before = redacted[max(0, m.start() - 5) : m.start()].strip()
            if before.lower() not in {"mr.", "mrs.", "ms.", "dr."}:
                categories.append("name")
                spans.append((m.start(), m.end()))
                redacted = redacted[: m.start()] + "[REDACTED_NAME]" + redacted[m.end() :]

    return PIIRedactionResult(
        original=text,
        redacted=redacted,
        categories=categories,
        spans=spans,
    )


# ──────────────────────────────────────────────────────────────────────
# Redact PII from chunk records
# ──────────────────────────────────────────────────────────────────────

def redact_chunk_record(record: dict[str, Any]) -> dict[str, Any]:
    """Redact PII from a chunk record's text_redacted field.

    Returns a new dict with text_redacted PII-masked; other fields preserved.
    """
    text = record.get("text_redacted", record.get("text", ""))
    result = redact_pii(text, names=record.get("configurable_names"))
    new_record = dict(record)
    new_record["text_redacted"] = result.redacted
    new_record["pii_redaction_report"] = {
        "original_categories": result.categories,
        "redacted_spans_count": len(result.spans),
        "pii_items_found": len(result.spans),
    }
    return new_record