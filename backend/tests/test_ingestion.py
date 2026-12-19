from datetime import datetime, timezone
from pathlib import Path
import docx
import io

from app.services.ingestion import (
    MAX_ATOMS_PER_FILE,
    _heuristic_csv_mapping,
    chunk_narrative_text,
    parse_docx_bytes,
    parse_ics_bytes,
    sanitize_filename,
)


def test_sanitize_filename_blocks_path_traversal() -> None:
    assert sanitize_filename("../../etc/passwd") == "passwd"
    assert sanitize_filename("C:\\Users\\secret\\notes?.md") == "C__Users_secret_notes_.md" or sanitize_filename("C:/Users/secret/notes?.md") == "notes_.md"
    assert sanitize_filename("") == "upload.txt"


def test_parse_ics_bytes_expands_rrule_and_flags_after_hours() -> None:
    ics = (
        b"BEGIN:VCALENDAR\nVERSION:2.0\n"
        b"BEGIN:VEVENT\n"
        b"UID:ev-1@test\n"
        b"DTSTART:20260806T193000Z\n"
        b"DTEND:20260806T213000Z\n"
        b"RRULE:FREQ=WEEKLY;COUNT=3;BYDAY=TH\n"
        b"SUMMARY:Evening Sync\n"
        b"END:VEVENT\n"
        b"END:VCALENDAR\n"
    )
    specs = parse_ics_bytes(ics, 2026)
    assert len(specs) == 3
    assert all(s.modality == "CALENDAR_EVENT" for s in specs)
    assert all(s.month_key == "2026-08" for s in specs)
    assert all(s.numeric_value == 2.0 for s in specs)
    assert all(s.meta["after_hours"] is True for s in specs)


def test_chunk_narrative_text_splits_dated_log_lines() -> None:
    raw = (
        "2026-01-25 | Q1 kickoff notes.\n"
        "2026-04-22 | Q2 bottleneck log.\n"
        "2026-08-29 | Q3 release retro.\n"
    )
    specs = chunk_narrative_text(raw, 2026, default_category="retro")
    assert len(specs) == 3
    assert [s.month_key for s in specs] == ["2026-01", "2026-04", "2026-08"]
    assert all(s.modality == "NARRATIVE" for s in specs)


def test_parse_docx_bytes_extracts_paragraphs() -> None:
    doc = docx.Document()
    doc.add_paragraph("2026-07-20: Prepared async RFC templates.")
    doc.add_paragraph("2026-09-22: Cut recovery time by half.")
    buf = io.BytesIO()
    doc.save(buf)
    specs = parse_docx_bytes(buf.getvalue(), 2026)
    assert len(specs) == 2
    assert specs[0].month_key == "2026-07"
    assert specs[1].month_key == "2026-09"


def test_heuristic_csv_mapping_detects_spend_and_dates() -> None:
    headers = ["date", "description", "category", "amount_usd"]
    rows = [{"date": "2026-04-16", "description": "Flight", "category": "travel", "amount_usd": "640.00"}]
    mapping = _heuristic_csv_mapping(headers, rows)
    assert mapping["date_col"] == "date"
    assert mapping["numeric_col"] == "amount_usd"
    assert mapping["category_col"] == "category"
    assert mapping["is_spend"] is True
    assert MAX_ATOMS_PER_FILE == 2000
