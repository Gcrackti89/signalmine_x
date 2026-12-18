# SignalMine X — Chunker
# Stable chunk ID generation, SHA-256 source hashes, offset tracking

from __future__ import annotations

import hashlib
from typing import Any

# ──────────────────────────────────────────────────────────────────────
# SHA-256 source hash
# ──────────────────────────────────────────────────────────────────────

def source_hash(text: str) -> str:
    """Compute SHA-256 hash of source text.

    Returns a 64-character hex string.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ──────────────────────────────────────────────────────────────────────
# Stable chunk ID generation
# ──────────────────────────────────────────────────────────────────────

def chunk_id(
    source_hash_value: str,
    offset_start: int,
    offset_end: int,
    speaker: str | None = None,
) -> str:
    """Generate a stable chunk ID from source hash and character offsets.

    Format: CHK:{source_hash}:{start}:{end}[:{speaker}] if speaker provided.
    """
    parts = [f"{source_hash_value}", f"{offset_start}", f"{offset_end}"]
    if speaker:
        parts.append(speaker)
    return "CHK:" ":".join(parts)


# ──────────────────────────────────────────────────────────────────────
# Paragraph-based chunking for narrative text
# ──────────────────────────────────────────────────────────────────────

def chunk_by_paragraphs(
    text: str,
    source_hash_value: str,
    min_chars: int = 50,
    max_chars: int = 1000,
) -> list[dict[str, Any]]:
    """Chunk text by paragraph boundaries with size bounds.

    Each chunk has:
    - chunk_id: stable identifier
    - start_offset / end_offset: character offsets in the original text
    - content_hash: hash of the chunk content (for deduplication)

    Args:
        text: The full transcript text to chunk.
        source_hash: Pre-computed SHA-256 hash of the full source text.
        min_chars: Minimum characters per chunk.
        max_chars: Maximum characters per chunk.

    Returns:
        List of chunk dicts with keys: chunk_id, source_id, text_redacted,
        start_offset, end_offset, content_hash, speaker (if found).
    """
    # Simple paragraph split on double newlines
    paragraphs = [p for p in text.split("\n\n") if p.strip()]

    chunks: list[dict[str, Any]] = []
    offset = 0

    for para in paragraphs:
        para_start = offset
        para_end = offset + len(para)
        para_chars = len(para)

        if para_chars < min_chars:
            # Merge with next paragraph
            if chunks:
                # Add to last chunk
                last = chunks[-1]
                last["text_redacted"] = last.get("text_redacted", "") + " " + para
                last["end_offset"] = para_end
                last["end_offset"] = (
                    last["end_offset"]  # noqa: E702 - intentional assignment
                )
                # Recalculate chunk_id if needed
                last["content_hash"] = hashlib.sha256(
                    last.get("text_redacted", "").encode("utf-8")
                ).hexdigest()
            else:
                # First chunk too small; just include it
                chunks.append(
                    {
                        "chunk_id": chunk_id(source_hash_value, para_start, para_end),
                        "source_id": "",
                        "text_redacted": para,
                        "start_offset": para_start,
                        "end_offset": para_end,
                        "content_hash": source_hash(para),
                    }
                )
        elif para_chars > max_chars:
            # Split large paragraph into sub-chunks
            sub_chunks = _split_large_paragraph(
                para,
                source_hash_value,
                min_chars,
                max_chars,
                para_start,
            )
            chunks.extend(sub_chunks)
        else:
            # Normal-sized chunk
            chunks.append(
                {
                    "chunk_id": chunk_id(source_hash_value, para_start, para_end),
                    "source_id": "",
                    "text_redacted": para,
                    "start_offset": para_start,
                    "end_offset": para_end,
                    "content_hash": source_hash(para),
                }
            )

        offset = para_end

    return chunks


def _split_large_paragraph(
    para: str,
    source_hash: str,
    min_chars: int,
    max_chars: int,
    start_offset: int,
) -> list[dict[str, Any]]:
    """Split a large paragraph into smaller chunks respecting min/max bounds."""
    chars = len(para)
    chunks: list[dict[str, Any]] = []
    pos = 0

    while pos < chars:
        end = min(pos + max_chars, chars)
        # Try to break at a sentence boundary near max_chars
        if end < chars:
            # Look for sentence boundary (period followed by space or end)
            lookback = min(50, chars - pos)
            search_end = end + lookback
            if search_end > chars:
                search_end = chars
            period_idx = para.rfind(". ", pos, search_end)
            if period_idx > pos:
                end = period_idx + 1  # include the period

        chunk_text = para[pos:end].strip()
        chunk_end = start_offset + pos + len(chunk_text)

        chunks.append(
            {
                "chunk_id": chunk_id(
                    source_hash, start_offset + pos, chunk_end
                ),
                "source_id": "",
                "text_redacted": chunk_text,
                "start_offset": start_offset + pos,
                "end_offset": chunk_end,
                "content_hash": source_hash(chunk_text),
            }
        )

        pos = end

    return chunks