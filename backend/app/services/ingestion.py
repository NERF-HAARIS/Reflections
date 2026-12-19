import csv
import io
import json
import re
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

import docx
import icalendar
import pypdf
import recurring_ical_events
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.llm_router import (
    extract_text_content,
    get_embeddings_model,
    get_llm_with_fallback,
)
from app.models.evidence import EvidenceAtom, Source
from app.models.workspace import Workspace
from app.services.telemetry import recompute_monthly_telemetry

SUPPORTED_EXTENSIONS = {".ics", ".csv", ".md", ".txt", ".pdf", ".docx"}

_MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}


@dataclass
class ParsedAtomSpec:
    modality: str  # NARRATIVE | CALENDAR_EVENT | QUANTITATIVE_ROW
    occurred_at: datetime | None
    month_key: str
    content: str
    numeric_value: float | None
    category: str | None
    meta: dict


def _decode_bytes(raw_bytes: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw_bytes.decode("utf-8", errors="replace")


def _to_utc_datetime(value: object, default_year: int) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, 12, 0, tzinfo=timezone.utc)
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        # ISO date YYYY-MM-DD
        iso_match = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
        if iso_match:
            y, m, d = int(iso_match.group(1)), int(iso_match.group(2)), int(iso_match.group(3))
            try:
                return datetime(y, m, d, 12, 0, tzinfo=timezone.utc)
            except ValueError:
                pass
        # Month name + day, optional year (e.g., Aug 14, 2026 or August 14)
        named_match = re.search(
            r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t|tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+(\d{1,2})(?:,?\s*(\d{4}))?\b",
            s,
            re.IGNORECASE,
        )
        if named_match:
            month_num = _MONTH_MAP[named_match.group(1).lower()]
            day_num = int(named_match.group(2))
            year_num = int(named_match.group(3)) if named_match.group(3) else default_year
            try:
                return datetime(year_num, month_num, day_num, 12, 0, tzinfo=timezone.utc)
            except ValueError:
                pass
        # US slash MM/DD/YYYY
        slash_match = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
        if slash_match:
            m, d, y = int(slash_match.group(1)), int(slash_match.group(2)), int(slash_match.group(3))
            if y < 100:
                y += 2000
            try:
                return datetime(y, m, d, 12, 0, tzinfo=timezone.utc)
            except ValueError:
                pass
    return None


def _month_key_from_dt(dt: datetime | None, default_year: int) -> str:
    if dt is None:
        return f"{default_year}-01"
    return f"{dt.year}-{dt.month:02d}"


def _infer_source_type(filename: str, explicit_type: str | None = None) -> str:
    if explicit_type and explicit_type in {"JOURNAL", "CALENDAR", "CSV", "LOG", "RETRO"}:
        return explicit_type
    ext = Path(filename).suffix.lower()
    lower_name = filename.lower()
    if ext == ".ics":
        return "CALENDAR"
    if ext == ".csv":
        return "CSV"
    if "retro" in lower_name:
        return "RETRO"
    if "log" in lower_name:
        return "LOG"
    return "JOURNAL"


def parse_ics_bytes(raw_bytes: bytes, year: int) -> list[ParsedAtomSpec]:
    """Parse an .ics calendar export strictly in memory with recurring event expansion."""
    cal = icalendar.Calendar.from_ical(raw_bytes)
    start_bound = datetime(year, 1, 1, 0, 0, tzinfo=timezone.utc)
    end_bound = datetime(year, 12, 31, 23, 59, tzinfo=timezone.utc)

    try:
        events = recurring_ical_events.of(cal).between(start_bound, end_bound)
    except Exception:
        events = []

    # Fallback if events exist outside the workspace default year or recurring expansion returned none
    if not events:
        events = [comp for comp in cal.walk() if comp.name == "VEVENT"]

    specs: list[ParsedAtomSpec] = []
    for ev in events:
        summary = str(ev.get("SUMMARY", "Untitled calendar event")).strip()
        description = str(ev.get("DESCRIPTION", "")).strip()
        dtstart_prop = ev.get("DTSTART")
        dtend_prop = ev.get("DTEND")
        if dtstart_prop is None:
            continue

        start_dt = _to_utc_datetime(dtstart_prop.dt, year)
        end_dt = _to_utc_datetime(dtend_prop.dt, year) if dtend_prop is not None else None
        if start_dt is None:
            continue

        duration_hours = 1.0
        if end_dt is not None and end_dt > start_dt:
            raw_hours = (end_dt - start_dt).total_seconds() / 3600.0
            # Cap all-day blocks at 8h work weight to avoid inflating meeting metrics
            duration_hours = round(min(raw_hours, 8.0) if raw_hours >= 24 else raw_hours, 2)

        is_raw_datetime = isinstance(dtstart_prop.dt, datetime)
        after_hours = False
        if is_raw_datetime:
            local_hour = dtstart_prop.dt.hour
            after_hours = local_hour >= 19 or local_hour < 7 or start_dt.weekday() >= 5

        desc_part = f" — {description[:180]}" if description else ""
        content = f"{summary} ({duration_hours:.1f}h scheduled){desc_part}"
        specs.append(
            ParsedAtomSpec(
                modality="CALENDAR_EVENT",
                occurred_at=start_dt,
                month_key=_month_key_from_dt(start_dt, year),
                content=content,
                numeric_value=duration_hours,
                category="meetings",
                meta={"after_hours": after_hours, "summary": summary},
            )
        )

    return specs


def _heuristic_csv_mapping(headers: list[str], sample_rows: list[dict]) -> dict:
    lower_headers = {h.lower(): h for h in headers}
    date_col = None
    numeric_col = None
    category_col = None
    is_spend = False

    for lh, orig in lower_headers.items():
        if date_col is None and any(k in lh for k in ("date", "time", "day", "month", "created", "occurred")):
            date_col = orig
        if numeric_col is None and any(k in lh for k in ("amount", "cost", "spend", "price", "total", "hours", "duration", "count", "value")):
            numeric_col = orig
            if any(k in lh for k in ("amount", "cost", "spend", "price", "usd", "inr", "eur")):
                is_spend = True
        if category_col is None and any(k in lh for k in ("category", "type", "tag", "group", "severity")):
            category_col = orig

    # Fallback numeric detection from sample rows
    if numeric_col is None and sample_rows:
        for h in headers:
            if h == date_col:
                continue
            val = str(sample_rows[0].get(h, "")).replace("$", "").replace(",", "").strip()
            try:
                float(val)
                numeric_col = h
                break
            except ValueError:
                continue

    text_cols = [h for h in headers if h not in {date_col, numeric_col, category_col}]
    if not text_cols:
        text_cols = [h for h in headers if h != date_col]

    return {
        "date_col": date_col,
        "text_cols": text_cols[:3],
        "numeric_col": numeric_col,
        "category_col": category_col,
        "is_spend": is_spend,
    }


async def _map_csv_columns(headers: list[str], sample_rows: list[dict]) -> dict:
    """Use 1 fast_util LLM call on headers + 5 sample rows, falling back cleanly to heuristics."""
    heuristic = _heuristic_csv_mapping(headers, sample_rows)
    if not headers:
        return heuristic

    prompt = (
        "Map the CSV headers to structured schema fields for an annual reflection ledger.\n"
        f"Headers: {json.dumps(headers)}\n"
        f"Sample rows: {json.dumps(sample_rows[:5], default=str)}\n\n"
        "Return ONLY valid JSON with keys:\n"
        '- "date_col": exact header name for date/timestamp or null\n'
        '- "text_cols": list of 1-3 exact header names describing what happened\n'
        '- "numeric_col": exact header name for main numeric metric (amount/hours/count) or null\n'
        '- "category_col": exact header name for category/tag or null\n'
        '- "is_spend": boolean (true if numeric_col represents money spent)\n'
    )
    try:
        llm = get_llm_with_fallback("fast_util", temperature=0.0)
        resp = await llm.ainvoke(prompt)
        raw = extract_text_content(resp.content)
        json_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group(0))
            header_set = set(headers)
            date_col = parsed.get("date_col") if parsed.get("date_col") in header_set else heuristic["date_col"]
            numeric_col = parsed.get("numeric_col") if parsed.get("numeric_col") in header_set else heuristic["numeric_col"]
            category_col = parsed.get("category_col") if parsed.get("category_col") in header_set else heuristic["category_col"]
            text_cols = [c for c in (parsed.get("text_cols") or []) if c in header_set] or heuristic["text_cols"]
            return {
                "date_col": date_col,
                "text_cols": text_cols,
                "numeric_col": numeric_col,
                "category_col": category_col,
                "is_spend": bool(parsed.get("is_spend", heuristic["is_spend"])),
            }
    except Exception:
        pass
    return heuristic


async def parse_csv_bytes(raw_bytes: bytes, year: int) -> list[ParsedAtomSpec]:
    text = _decode_bytes(raw_bytes)
    reader = csv.DictReader(io.StringIO(text))
    headers = list(reader.fieldnames or [])
    rows = [dict(r) for r in reader if any(str(v or "").strip() for v in r.values())]
    if not rows:
        return []

    mapping = await _map_csv_columns(headers, rows[:5])
    date_col = mapping["date_col"]
    text_cols = mapping["text_cols"]
    numeric_col = mapping["numeric_col"]
    category_col = mapping["category_col"]
    is_spend = mapping["is_spend"]

    specs: list[ParsedAtomSpec] = []
    for row in rows:
        dt = _to_utc_datetime(row.get(date_col), year) if date_col else None
        num_val: float | None = None
        if numeric_col and row.get(numeric_col) is not None:
            cleaned_num = re.sub(r"[^\d.\-]", "", str(row[numeric_col]))
            if cleaned_num:
                try:
                    num_val = float(cleaned_num)
                except ValueError:
                    num_val = None

        cat = str(row.get(category_col, "")).strip()[:120] if category_col else None
        if not cat and is_spend:
            cat = "expense"

        text_parts = [f"{c}: {str(row.get(c, '')).strip()}" for c in text_cols if str(row.get(c, "")).strip()]
        if num_val is not None:
            text_parts.append(f"value: {num_val}")
        if cat:
            text_parts.append(f"category: {cat}")

        content = " | ".join(text_parts).strip()
        if not content:
            continue

        specs.append(
            ParsedAtomSpec(
                modality="QUANTITATIVE_ROW",
                occurred_at=dt,
                month_key=_month_key_from_dt(dt, year),
                content=content,
                numeric_value=num_val,
                category=cat or None,
                meta={"is_spend": is_spend, "raw_date": row.get(date_col) if date_col else None},
            )
        )

    return specs


def chunk_narrative_text(text: str, year: int, default_category: str = "journal") -> list[ParsedAtomSpec]:
    """Chunk markdown, plain text, PDF, or DOCX text by headings/date-sections or paragraphs."""
    normalized = text.replace("\r\n", "\n").strip()
    if not normalized:
        return []

    # Split on markdown headings or blank-line boundaries
    raw_sections = re.split(r"\n(?=#{1,3}\s)|(?:\n\s*\n)", normalized)
    chunks: list[str] = []
    buffer = ""
    for sec in raw_sections:
        part = sec.strip()
        if not part:
            continue
        # Start a new chunk if the section begins with a heading or explicit date, or buffer grows > 700 chars
        starts_with_marker = bool(re.match(r"^(?:#{1,3}\s|\d{4}-\d{2}-\d{2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2})", part, re.IGNORECASE))
        if buffer and (starts_with_marker or len(buffer) + len(part) > 850):
            chunks.append(buffer.strip())
            buffer = part
        else:
            buffer = f"{buffer}\n\n{part}".strip() if buffer else part
    if buffer.strip():
        chunks.append(buffer.strip())

    specs: list[ParsedAtomSpec] = []
    last_dt: datetime | None = None
    for chunk in chunks:
        dt = _to_utc_datetime(chunk[:140], year) or last_dt
        if dt is not None:
            last_dt = dt
        specs.append(
            ParsedAtomSpec(
                modality="NARRATIVE",
                occurred_at=dt,
                month_key=_month_key_from_dt(dt, year),
                content=chunk,
                numeric_value=None,
                category=default_category,
                meta={},
            )
        )
    return specs


def parse_pdf_bytes(raw_bytes: bytes, year: int) -> list[ParsedAtomSpec]:
    reader = pypdf.PdfReader(io.BytesIO(raw_bytes))
    pages_text = [page.extract_text() or "" for page in reader.pages]
    return chunk_narrative_text("\n\n".join(pages_text), year, default_category="document")


def parse_docx_bytes(raw_bytes: bytes, year: int) -> list[ParsedAtomSpec]:
    document = docx.Document(io.BytesIO(raw_bytes))
    paras = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    return chunk_narrative_text("\n\n".join(paras), year, default_category="document")


async def _next_ref_counter(db: AsyncSession, workspace_id: uuid.UUID) -> int:
    rows = await db.execute(
        select(EvidenceAtom.ref_code).where(EvidenceAtom.workspace_id == workspace_id)
    )
    max_num = 0
    for code in rows.scalars().all():
        match = re.search(r"(\d+)$", code or "")
        if match:
            max_num = max(max_num, int(match.group(1)))
    return max_num + 1


async def _embed_in_batches(atoms: list[EvidenceAtom], batch_size: int = 40) -> None:
    if not atoms:
        return
    try:
        model = get_embeddings_model()
        for start in range(0, len(atoms), batch_size):
            batch = atoms[start : start + batch_size]
            vectors = await model.aembed_documents([a.content for a in batch])
            for atom, vec in zip(batch, vectors):
                atom.embedding = vec
    except Exception as exc:
        print(f"[ingestion] Embedding batch skipped ({type(exc).__name__}: {exc})")


async def ingest_uploaded_file(
    db: AsyncSession,
    workspace: Workspace,
    filename: str,
    raw_bytes: bytes,
    is_private: bool = False,
    explicit_source_type: str | None = None,
) -> Source:
    """Parse an uploaded file in memory, persist Source + EvidenceAtoms, embed, and recompute telemetry."""
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(SUPPORTED_EXTENSIONS))}")

    if ext == ".ics":
        specs = parse_ics_bytes(raw_bytes, workspace.year)
    elif ext == ".csv":
        specs = await parse_csv_bytes(raw_bytes, workspace.year)
    elif ext == ".pdf":
        specs = parse_pdf_bytes(raw_bytes, workspace.year)
    elif ext == ".docx":
        specs = parse_docx_bytes(raw_bytes, workspace.year)
    else:
        specs = chunk_narrative_text(_decode_bytes(raw_bytes), workspace.year)

    if not specs:
        raise ValueError(f"No extractable records found in '{filename}'.")

    source_type = _infer_source_type(filename, explicit_source_type)
    source = Source(
        workspace_id=workspace.id,
        filename=filename,
        source_type=source_type,
        is_private=is_private,
        atom_count=len(specs),
    )
    db.add(source)
    await db.flush()

    counter = await _next_ref_counter(db, workspace.id)
    atoms: list[EvidenceAtom] = []
    for offset, spec in enumerate(specs):
        atom = EvidenceAtom(
            workspace_id=workspace.id,
            source_id=source.id,
            ref_code=f"EV-{counter + offset:03d}",
            modality=spec.modality,
            occurred_at=spec.occurred_at,
            month_key=spec.month_key,
            content=spec.content,
            numeric_value=spec.numeric_value,
            category=spec.category,
            meta=spec.meta,
            is_private=is_private,
        )
        db.add(atom)
        atoms.append(atom)

    await db.flush()
    await _embed_in_batches(atoms)
    await recompute_monthly_telemetry(db, workspace.id, year=workspace.year)
    workspace.status = "READY"
    await db.commit()
    await db.refresh(source)
    return source


async def ingest_pasted_note(
    db: AsyncSession,
    workspace: Workspace,
    title: str,
    content: str,
    occurred_date: str | None = None,
    source_type: str = "JOURNAL",
    is_private: bool = False,
) -> Source:
    """Persist a quick-pasted journal or retrospective note in memory."""
    specs = chunk_narrative_text(content, workspace.year, default_category=source_type.lower())
    if not specs:
        raise ValueError("Note content is empty.")

    explicit_dt = _to_utc_datetime(occurred_date, workspace.year) if occurred_date else None
    if explicit_dt is not None:
        for spec in specs:
            if spec.occurred_at is None:
                spec.occurred_at = explicit_dt
                spec.month_key = _month_key_from_dt(explicit_dt, workspace.year)

    safe_title = title.strip() or "quick_note.md"
    if not Path(safe_title).suffix:
        safe_title = f"{safe_title}.md"

    source = Source(
        workspace_id=workspace.id,
        filename=safe_title,
        source_type=source_type if source_type in {"JOURNAL", "RETRO", "LOG"} else "JOURNAL",
        is_private=is_private,
        atom_count=len(specs),
    )
    db.add(source)
    await db.flush()

    counter = await _next_ref_counter(db, workspace.id)
    atoms: list[EvidenceAtom] = []
    for offset, spec in enumerate(specs):
        atom = EvidenceAtom(
            workspace_id=workspace.id,
            source_id=source.id,
            ref_code=f"EV-{counter + offset:03d}",
            modality=spec.modality,
            occurred_at=spec.occurred_at,
            month_key=spec.month_key,
            content=spec.content,
            numeric_value=spec.numeric_value,
            category=spec.category,
            meta=spec.meta,
            is_private=is_private,
        )
        db.add(atom)
        atoms.append(atom)

    await db.flush()
    await _embed_in_batches(atoms)
    await recompute_monthly_telemetry(db, workspace.id, year=workspace.year)
    workspace.status = "READY"
    await db.commit()
    await db.refresh(source)
    return source
