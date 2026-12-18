"""Basic PROMPT 2 tests - focused on core functionality."""

from __future__ import annotations

import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ingestion.chunker import chunk_by_paragraphs, chunk_id, source_hash
from ingestion.pii_redactor import redact_pii


def test_chunk_id_deterministic():
    """chunk_id produces stable IDs."""
    h = "a" * 64
    id1 = chunk_id(h, 0, 50, speaker="Alice")
    id2 = chunk_id(h, 0, 50, speaker="Alice")
    assert id1 == id2


def test_chunk_id_with_speaker():
    """chunk_id includes speaker tag."""
    id_with = chunk_id("h" * 64, 0, 10, speaker="Alice")
    id_without = chunk_id("h" * 64, 0, 10, speaker=None)
    assert "Alice" in id_with
    assert "Alice" not in id_without


def test_source_hash_sha256():
    """source_hash produces 64-char hex string."""
    h = source_hash("test content")
    assert len(h) == 64
    assert all(c in "0123456789abcdef" for c in h)


def test_redact_pii_email():
    """Email PII redaction."""
    result = redact_pii("Contact user@example.com")
    assert "[REDACTED_EMAIL]" in result.redacted


def test_redact_pii_phone():
    """Phone PII redaction."""
    result = redact_pii("Call (555) 123-4567")
    assert "[REDACTED_PHONE]" in result.redacted


def test_redact_pii_names():
    """Name PII redaction with configured names."""
    result = redact_pii("John Doe said yes", names=["John Doe"])
    assert "[REDACTED_NAME]" in result.redacted


def test_chunk_by_paragraphs():
    """Paragraph chunking produces valid chunks."""
    text = "First paragraph.\n\nSecond paragraph."
    chunks = chunk_by_paragraphs(text, source_hash("test"), min_chars=1, max_chars=1000)
    assert len(chunks) >= 1
    for c in chunks:
        assert "chunk_id" in c
        assert "start_offset" in c
        assert "end_offset" in c
        assert "text_redacted" in c