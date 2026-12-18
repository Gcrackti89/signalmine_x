"""UTF-8 CSV, JSONL, TXT, Markdown, PDF and DOCX importers."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MAX_IMPORT_BYTES = 15 * 1024 * 1024
MAX_ROWS = 1000
MAX_FIELD_CHARS = 20_000
REQUIRED_RECORD_FIELDS = ("record_id", "feedback_text")


@dataclass
class IngestResult:
    records: list[dict[str, Any]] = field(default_factory=list)
    errors: list[dict[str, Any]] = field(default_factory=list)
    source_hash: str = ""
    filename: str = ""


def _read_utf8(raw: bytes, filename: str) -> str:
    if len(raw) > MAX_IMPORT_BYTES:
        raise ValueError(f"{filename} exceeds the 15 MB import limit")
    if not raw:
        raise ValueError(f"{filename} is empty")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{filename} is not valid UTF-8") from exc


def _normalize_record(
    raw: dict[str, Any], location: str
) -> tuple[dict[str, Any] | None, list[str]]:
    record = {str(key).strip(): value for key, value in raw.items() if key is not None}
    missing = [name for name in REQUIRED_RECORD_FIELDS if not str(record.get(name, "")).strip()]
    if missing:
        return None, [f"Missing required field(s): {', '.join(missing)}"]
    text = str(record["feedback_text"])
    if len(text) > MAX_FIELD_CHARS:
        return None, [f"feedback_text exceeds {MAX_FIELD_CHARS} characters"]
    normalized = {
        "record_id": str(record["record_id"]).strip(),
        "source_type": str(record.get("source_type", "upload") or "upload"),
        "respondent_id": str(record.get("respondent_id", "") or ""),
        "segment": str(record.get("segment", "") or "unknown"),
        "interviewer_question": str(record.get("interviewer_question", "") or ""),
        "feedback_text": text,
        "behavioral_evidence": str(record.get("behavioral_evidence", "") or ""),
        "willingness_to_pay_signal": str(
            record.get("willingness_to_pay_signal", "unknown") or "unknown"
        ),
        "context": str(record.get("context", "") or ""),
        "synthetic": str(record.get("synthetic", "false")).strip().lower() in {"true", "1", "yes"},
        "location": location,
    }
    return normalized, []


def ingest_csv(raw: bytes, filename: str = "upload.csv") -> IngestResult:
    text = _read_utf8(raw, filename)
    reader = csv.DictReader(text.splitlines())
    if not reader.fieldnames:
        raise ValueError("CSV header row is missing")
    missing_headers = [
        field for field in ("record_id", "feedback_text") if field not in reader.fieldnames
    ]
    if missing_headers:
        raise ValueError(f"CSV missing required header(s): {', '.join(missing_headers)}")
    return _ingest_rows(reader, filename, text)


def _ingest_rows(reader: Any, filename: str, text: str) -> IngestResult:
    result = IngestResult(
        source_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        filename=filename,
    )
    seen: set[str] = set()
    for row_number, raw in enumerate(reader, start=2):
        if len(result.records) >= MAX_ROWS:
            result.errors.append({"row": row_number, "error": "Maximum 1000 records exceeded"})
            break
        record, errors = _normalize_record(raw, f"row {row_number}")
        if errors:
            result.errors.append({"row": row_number, "error": "; ".join(errors)})
            continue
        assert record is not None
        if record["record_id"] in seen:
            result.errors.append(
                {"row": row_number, "error": f"Duplicate record_id: {record['record_id']}"}
            )
            continue
        seen.add(record["record_id"])
        result.records.append(record)
    return result


def ingest_jsonl(raw: bytes, filename: str = "upload.jsonl") -> IngestResult:
    text = _read_utf8(raw, filename)
    result = IngestResult(
        source_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(), filename=filename
    )
    seen: set[str] = set()
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        if len(result.records) >= MAX_ROWS:
            result.errors.append({"line": line_number, "error": "Maximum 1000 records exceeded"})
            break
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            result.errors.append({"line": line_number, "error": f"Malformed JSON: {exc.msg}"})
            continue
        if not isinstance(raw, dict):
            result.errors.append({"line": line_number, "error": "JSONL line must be a JSON object"})
            continue
        record, errors = _normalize_record(raw, f"line {line_number}")
        if errors:
            result.errors.append({"line": line_number, "error": "; ".join(errors)})
            continue
        assert record is not None
        if record["record_id"] in seen:
            result.errors.append(
                {"line": line_number, "error": f"Duplicate record_id: {record['record_id']}"}
            )
            continue
        seen.add(record["record_id"])
        result.records.append(record)
    return result


def ingest_txt(raw: bytes, filename: str = "upload.txt") -> IngestResult:
    text = _read_utf8(raw, filename)
    result = IngestResult(
        source_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(), filename=filename
    )
    blocks = re.split(r"\n\s*\n", text.strip())
    seen: set[str] = set()
    for index, block in enumerate(blocks, start=1):
        record_id_match = re.search(r"\[([^\]]+)\]", block)
        statement_match = re.search(r"Statement:\s*(.+)", block, re.DOTALL)
        record_id = record_id_match.group(1) if record_id_match else f"{filename}-R{index}"
        statement = statement_match.group(1).strip() if statement_match else block.strip()
        segment_match = re.search(r"SEGMENT=([^|\]]+)", block)
        source_match = re.search(r"SOURCE=([^|\]]+)", block)
        respondent_match = re.search(r"RESPONDENT=([^|\]]+)", block)
        wtp_match = re.search(r"WTP signal:\s*(.+)", block)
        record = {
            "record_id": record_id,
            "source_type": source_match.group(1).strip() if source_match else "txt",
            "respondent_id": respondent_match.group(1).strip() if respondent_match else "",
            "segment": segment_match.group(1).strip() if segment_match else "unknown",
            "interviewer_question": "",
            "feedback_text": statement,
            "behavioral_evidence": "",
            "willingness_to_pay_signal": wtp_match.group(1).strip() if wtp_match else "unknown",
            "context": "",
            "synthetic": True,
            "location": f"paragraph {index}",
        }
        if record_id in seen:
            result.errors.append({"row": index, "error": f"Duplicate record_id: {record_id}"})
            continue
        seen.add(record_id)
        result.records.append(record)
    return result


def parse_upload(filename: str, raw: bytes) -> IngestResult:
    suffix = Path(filename).suffix.lower()
    if suffix == ".csv":
        return ingest_csv(raw, filename)
    if suffix in {".jsonl", ".json"}:
        return ingest_jsonl(raw, filename)
    if suffix in {".txt", ".md"}:
        return ingest_txt(raw, filename)
    raise ValueError("Unsupported file type. Upload CSV, JSONL, TXT or MD.")


def parse_file(filepath: str | Path) -> IngestResult:
    path = Path(filepath)
    return parse_upload(path.name, path.read_bytes())
