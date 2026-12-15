"""Builds stable passage records from parsed content."""

import json
from typing import List, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class PassageRecord:
    """A single passage record."""
    passage_id: str
    document_id: str
    document_title: str
    version: str
    format: str
    page_number: int | None
    row_number: int | None
    section: str
    text: str
    publication_date: str
    effective_from: str | None
    effective_to: str | None
    amendment_relationship: str | None
    source_status: str


def generate_passage_id(document_id: str, section: str, page_number: int | None = None, row_number: int | None = None) -> str:
    """Generate a stable, deterministic passage ID.

    Prefer explicit semantic IDs (e.g. BUR-001::ELIGIBILITY::CGPA_MIN) when
    the section already encodes the full semantic path.
    """
    section = section.strip()
    # If section already looks like a full semantic path, use document+section.
    if "::" in section or section.upper() in {"GENERAL"}:
        base = f"{document_id}::{section}"
    else:
        base = f"{document_id}::{section}"

    # Avoid adding page/row when section is already a semantic identifier that
    # should be stable across runs (required examples have no page suffix).
    # Keep page/row only for generic sections.
    if section.upper().startswith("GENERAL") or section.upper().startswith("PAGE_") or section.upper().startswith("ROW_"):
        if page_number is not None:
            base += f"::PAGE_{page_number}"
        if row_number is not None:
            base += f"::ROW_{row_number}"
    return base


def build_passages(parsed_passages: List[Dict[str, Any]]) -> List[PassageRecord]:
    """Convert parsed passage dicts to PassageRecord objects with stable IDs."""
    records: List[PassageRecord] = []
    seen_ids: Dict[str, int] = {}

    for p in parsed_passages:
        # Use explicit passage_id if provided by parser (preferred for semantic IDs).
        passage_id = p.get("passage_id") or generate_passage_id(
            p["document_id"],
            p["section"],
            p.get("page_number"),
            p.get("row_number"),
        )

        if passage_id in seen_ids:
            seen_ids[passage_id] += 1
            passage_id = f"{passage_id}::DUP_{seen_ids[passage_id]}"
        else:
            seen_ids[passage_id] = 0

        records.append(PassageRecord(
            passage_id=passage_id,
            document_id=p["document_id"],
            document_title=p["document_title"],
            version=p["version"],
            format=p["format"],
            page_number=p.get("page_number"),
            row_number=p.get("row_number"),
            section=p["section"],
            text=p["text"],
            publication_date=p["publication_date"],
            effective_from=p.get("effective_from"),
            effective_to=p.get("effective_to"),
            amendment_relationship=p.get("amendment_relationship"),
            source_status=p["source_status"],
        ))

    return records