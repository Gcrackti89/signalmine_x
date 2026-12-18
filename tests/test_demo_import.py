from pathlib import Path

from src.ingestion.parsers import parse_upload

DEMO = Path(__file__).resolve().parent.parent / "data" / "synthetic_demo"


def test_csv_demo_import_has_24_records():
    result = parse_upload(
        "signalmine_demo_dataset.csv",
        (DEMO / "signalmine_demo_dataset.csv").read_bytes(),
    )
    assert len(result.records) == 24
    assert not result.errors
    assert result.records[0]["feedback_text"].startswith("I had lecture slides")
    assert all(record["synthetic"] is True for record in result.records)


def test_jsonl_preserves_exact_quote_and_unicode():
    raw = (
        '{"record_id":"X-1","feedback_text":"L’étude coûte 5 €.","synthetic":true}\n'
        '{"record_id":"X-2","feedback_text":"Second café note","synthetic":"true"}\n'
    ).encode()
    result = parse_upload("sample.jsonl", raw)
    assert len(result.records) == 2
    assert result.records[0]["feedback_text"] == "L’étude coûte 5 €."


def test_csv_row_errors_are_structured():
    raw = b"record_id,feedback_text\nSMX-1,\n,Missing id\n"
    result = parse_upload("bad.csv", raw)
    assert len(result.errors) == 2
    assert result.records == []


def test_duplicate_ids_are_quarantined():
    raw = b"record_id,feedback_text\nX1,First exact quote\nX1,Second exact quote\n"
    result = parse_upload("duplicate.csv", raw)
    assert len(result.records) == 1
    assert len(result.errors) == 1
    assert "Duplicate record_id" in result.errors[0]["error"]


def test_unsupported_type_fails_closed():
    try:
        parse_upload("upload.xlsx", b"")
    except ValueError as exc:
        assert "Unsupported file type" in str(exc)
    else:
        raise AssertionError("unsupported file type was accepted")
