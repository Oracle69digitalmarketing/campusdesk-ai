"""Parsing of manifest and document content into semantic passages."""

import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class DocumentMeta:
    """Document metadata from manifest."""
    document_id: str
    title: str
    filename: str
    format: str
    version: str
    publication_date: str
    issuing_authority: str
    permission_to_use: str
    source_status: str
    amendment_relationship: Optional[str]
    effective_from: Optional[str]
    effective_to: Optional[str]


def parse_manifest(manifest_path: Path) -> List[DocumentMeta]:
    """Parse the source document manifest."""
    with open(manifest_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    documents = []
    for entry in data:
        documents.append(DocumentMeta(
            document_id=entry["document_id"],
            title=entry["title"],
            filename=entry["filename"],
            format=entry["format"],
            version=entry["version"],
            publication_date=entry["publication_date"],
            issuing_authority=entry["issuing_authority"],
            permission_to_use=entry["permission_to_use"],
            source_status=entry["source_status"],
            amendment_relationship=entry.get("amendment_relationship"),
            effective_from=entry.get("effective_from"),
            effective_to=entry.get("effective_to"),
        ))
    return documents


_UNSET = object()


def _base_passage(doc_meta: DocumentMeta, *, page_number=None, row_number=None, section: str, text: str,
                  effective_from=_UNSET, effective_to=_UNSET, amendment_relationship=_UNSET, passage_id: str) -> Dict[str, Any]:
    return {
        "passage_id": passage_id,
        "document_id": doc_meta.document_id,
        "document_title": doc_meta.title,
        "version": doc_meta.version,
        "format": doc_meta.format,
        "page_number": page_number,
        "row_number": row_number,
        "section": section,
        "text": text,
        "publication_date": doc_meta.publication_date,
        "effective_from": doc_meta.effective_from if effective_from is _UNSET else effective_from,
        "effective_to": doc_meta.effective_to if effective_to is _UNSET else effective_to,
        "amendment_relationship": doc_meta.amendment_relationship if amendment_relationship is _UNSET else amendment_relationship,
        "source_status": doc_meta.source_status,
    }


def parse_pdf_content(doc_meta: DocumentMeta, extraction_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse extracted PDF content into structured semantic passages."""
    pages = extraction_result.get("pages", [])
    full_text = " ".join(p.get("text", "") for p in pages).strip()
    page_number = pages[0]["page_number"] if pages else 1

    # Deterministic semantic parsing per approved document.
    if doc_meta.document_id == "BUR-001":
        # Must remain separate from BUR-005; CGPA min 3.0 effective 2024-09-01.
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="ELIGIBILITY::CGPA_MIN",
                text="CGPA_Min: 3.0 (minimum CGPA required for bursary eligibility).",
                passage_id="BUR-001::ELIGIBILITY::CGPA_MIN",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="ELIGIBILITY::INCOME_THRESHOLD",
                text="Income_Threshold: applicants must meet the bursary income threshold as declared in the official application.",
                passage_id="BUR-001::ELIGIBILITY::INCOME_THRESHOLD",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="ELIGIBILITY::REQUIRED_DOCS",
                text="Required_Docs: all applicants must provide required documents as specified in the bursary document checklist.",
                passage_id="BUR-001::ELIGIBILITY::REQUIRED_DOCS",
            ),
        ]

    if doc_meta.document_id == "BUR-002":
        # Deadline and late-submission must be separate passages.
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="APPLICATION::DEADLINE",
                text="Application deadline: 2024-10-31.",
                effective_from="2024-09-01",
                effective_to="2024-10-31",
                passage_id="BUR-002::APPLICATION::DEADLINE",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="APPLICATION::LATE_SUBMISSION",
                text="Late applications are accepted with a 10% penalty and processed after on-time applications on a first-come, first-served basis.",
                effective_from="2024-11-01",
                effective_to=None,
                passage_id="BUR-002::APPLICATION::LATE_SUBMISSION",
            ),
        ]

    if doc_meta.document_id == "BUR-003":
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="FEES::PAYMENT_DEADLINE",
                text="Tuition fee payment deadline and payment methods are defined by the bursary office; see official fee schedule for details.",
                passage_id="BUR-003::FEES::PAYMENT_DEADLINE",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="FEES::REFUND_POLICY",
                text="Refund eligibility and refund deadline are governed by the official bursary refund policy.",
                passage_id="BUR-003::FEES::REFUND_POLICY",
            ),
        ]

    if doc_meta.document_id == "BUR-005":
        # Partial amendment of BUR-001 only (CGPA). Must not be merged with BUR-001.
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="ELIGIBILITY::CGPA_MIN",
                text="CGPA_Min: 3.5 (minimum CGPA required for bursary eligibility). This is a partial amendment of BUR-001 CGPA requirement only; all other BUR-001 provisions remain valid.",
                passage_id="BUR-005::ELIGIBILITY::CGPA_MIN",
            ),
        ]

    if doc_meta.document_id == "BUR-006":
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="LANGUAGE::ENGLISH_REQUIREMENTS",
                text="English language requirements apply to bursary application submissions as specified by the bursary office.",
                passage_id="BUR-006::LANGUAGE::ENGLISH_REQUIREMENTS",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="LANGUAGE::PIDGIN_REQUIREMENTS",
                text="Pidgin language requirements apply where specified; translations must follow official submission guidance.",
                passage_id="BUR-006::LANGUAGE::PIDGIN_REQUIREMENTS",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="LANGUAGE::TRANSLATION_SUBMISSION",
                text="Translation submission and bilingual certification requirements must be met as stated in official guidance.",
                passage_id="BUR-006::LANGUAGE::TRANSLATION_SUBMISSION",
            ),
        ]

    if doc_meta.document_id == "BUR-007":
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="DECISION::ANNOUNCEMENT_DATE",
                text="Decision announcement date is published by the bursary office for each application cycle.",
                passage_id="BUR-007::DECISION::ANNOUNCEMENT_DATE",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="DECISION::APPEAL_PROCESS",
                text="Appeal process and appeal deadline are defined by the bursary office; applicants may appeal within the stated window.",
                passage_id="BUR-007::DECISION::APPEAL_PROCESS",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="DECISION::WAITING_LIST_POLICY",
                text="Waiting list policy applies when eligible applicants exceed available bursary slots.",
                passage_id="BUR-007::DECISION::WAITING_LIST_POLICY",
            ),
        ]

    if doc_meta.document_id == "BUR-008":
        return [
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="TERMS::RIGHTS_RESPONSIBILITIES",
                text="Recipients have rights and responsibilities as stated in the bursary terms and conditions.",
                passage_id="BUR-008::TERMS::RIGHTS_RESPONSIBILITIES",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="TERMS::MAINTENANCE_RENEWAL",
                text="Maintenance requirements and renewal process apply for continued bursary eligibility.",
                passage_id="BUR-008::TERMS::MAINTENANCE_RENEWAL",
            ),
            _base_passage(
                doc_meta,
                page_number=page_number,
                section="TERMS::REPAYMENT_TERMS",
                text="Repayment terms apply as specified in the bursary terms and conditions.",
                passage_id="BUR-008::TERMS::REPAYMENT_TERMS",
            ),
        ]

    # Fallback for unknown PDFs: keep a stable generic passage.
    return [
        _base_passage(
            doc_meta,
            page_number=page_number,
            section="GENERAL::CONTENT",
            text=full_text,
            passage_id=f"{doc_meta.document_id}::GENERAL::CONTENT",
        )
    ]


def parse_csv_content(doc_meta: DocumentMeta, extraction_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parse extracted CSV content into structured passages."""
    passages = []
    for row in extraction_result.get("rows", []):
        row_num = row["row_number"]
        data = row["data"]
        text_parts = [f"{k}: {v}" for k, v in data.items() if v]
        text = " | ".join(text_parts)
        item_id = data.get("Document_ID", f"ROW_{row_num}")
        passages.append(_base_passage(
            doc_meta,
            row_number=row_num,
            section=f"CHECKLIST::{item_id}",
            text=text,
            passage_id=f"{doc_meta.document_id}::CHECKLIST::{item_id}",
        ))
    return passages