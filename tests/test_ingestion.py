"""Tests for ingestion module."""

import json
import os
import sys
import tempfile
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.ingestion.extractor import extract_text_from_pdf, extract_text_from_csv
from app.ingestion.parser import parse_manifest, parse_pdf_content, parse_csv_content, DocumentMeta
from app.ingestion.passage_builder import build_passages, generate_passage_id
from app.ingestion.pipeline import run_ingestion


def test_pdf_extraction():
    """Test PDF text extraction."""
    raw_dir = Path("data/raw")
    pdf_path = raw_dir / "BUR-001.pdf"

    result = extract_text_from_pdf(Path(pdf_path))

    assert result["page_count"] == 1
    assert len(result["pages"]) == 1
    assert len(result["extraction_errors"]) == 0
    assert "CGPA_Min 3.0" in result["full_text"]


def test_csv_extraction():
    """Test CSV text extraction."""
    raw_dir = Path("data/raw")
    csv_path = raw_dir / "BUR-004.csv"

    result = extract_text_from_csv(Path(csv_path))

    assert result["row_count"] == 4
    assert result["headers"] == ["Document_ID", "Document_Name", "Format", "Required_For"]
    assert len(result["rows"]) == 4
    assert result["rows"][0]["data"]["Document_ID"] == "FULL-001"
    assert len(result["extraction_errors"]) == 0


def test_manifest_parsing():
    """Test manifest parsing."""
    manifest_path = Path("data/manifests/bursary_source_manifest.json")

    documents = parse_manifest(Path("data/manifests/bursary_source_manifest.json"))

    assert len(documents) == 8
    doc_ids = [d.document_id for d in documents]
    expected_ids = ["BUR-001", "BUR-002", "BUR-003", "BUR-004", "BUR-005", "BUR-006", "BUR-007", "BUR-008"]
    assert doc_ids == expected_ids

    # Check BUR-005 amendment relationship
    bur005 = next(d for d in documents if d.document_id == "BUR-005")
    assert bur005.amendment_relationship == "partial_amendment_of::BUR-001"


def test_pdf_content_parsing():
    """Test PDF content parsing into semantic passages."""
    doc_meta = DocumentMeta(
        document_id="BUR-001",
        title="Eligibility Criteria and Requirements",
        filename="BUR-001.pdf",
        format="PDF",
        version="v1.0",
        publication_date="2024-09-01",
        issuing_authority="Federal University of Aderin, Bursary Office",
        permission_to_use="Reusable with attribution",
        source_status="approved",
        amendment_relationship=None,
        effective_from="2024-09-01",
        effective_to=None,
    )
    extraction_result = {
        "pages": [{"page_number": 1, "text": "Fullname Department YearLevel CGPA_Min 3.0 Income_Threshold Required_Docs[All Applicants]"}],
        "page_count": 1,
    }
    passages = parse_pdf_content(doc_meta, extraction_result)
    assert [p["passage_id"] for p in passages] == [
        "BUR-001::ELIGIBILITY::CGPA_MIN",
        "BUR-001::ELIGIBILITY::INCOME_THRESHOLD",
        "BUR-001::ELIGIBILITY::REQUIRED_DOCS",
    ]
    assert passages[0]["text"] == "CGPA_Min: 3.0 (minimum CGPA required for bursary eligibility)."


def test_csv_content_parsing():
    """Test CSV content parsing into row passages."""
    doc_meta = DocumentMeta(
        document_id="BUR-004",
        title="Document Checklist",
        filename="BUR-004.csv",
        format="CSV",
        version="v1.1",
        publication_date="2024-10-15",
        issuing_authority="Federal University of Aderin, Bursary Office",
        permission_to_use="Reusable with attribution",
        source_status="approved",
        amendment_relationship=None,
        effective_from="2024-10-15",
        effective_to=None,
    )
    extraction_result = {
        "headers": ["Document_ID", "Document_Name", "Format", "Required_For"],
        "rows": [
            {"row_number": 1, "data": {"Document_ID": "FULL-001", "Document_Name": "Proof of Enrolment", "Format": "PDF", "Required_For": "All Applicants"}},
            {"row_number": 2, "data": {"Document_ID": "FULL-002", "Document_Name": "Income_Declaration", "Format": "PDF", "Required_For": "All Applicants"}},
        ],
        "row_count": 2,
    }
    passages = parse_csv_content(doc_meta, extraction_result)
    assert len(passages) == 2
    assert passages[0]["passage_id"] == "BUR-004::CHECKLIST::FULL-001"
    assert passages[0]["row_number"] == 1
    assert passages[0]["page_number"] is None
    assert passages[1]["passage_id"] == "BUR-004::CHECKLIST::FULL-002"


def test_passage_id_generation():
    """Test stable semantic passage ID generation."""
    assert generate_passage_id("BUR-001", "ELIGIBILITY::CGPA_MIN") == "BUR-001::ELIGIBILITY::CGPA_MIN"
    assert generate_passage_id("BUR-002", "APPLICATION::DEADLINE") == "BUR-002::APPLICATION::DEADLINE"
    assert generate_passage_id("BUR-002", "APPLICATION::LATE_SUBMISSION") == "BUR-002::APPLICATION::LATE_SUBMISSION"
    assert generate_passage_id("BUR-005", "ELIGIBILITY::CGPA_MIN") == "BUR-005::ELIGIBILITY::CGPA_MIN"
    assert generate_passage_id("BUR-004", "CHECKLIST::FULL-001", row_number=1) == "BUR-004::CHECKLIST::FULL-001"


def test_passage_builder_uniqueness():
    """Test that passage builder makes duplicate IDs explicit (never silent merge)."""
    passages = [
        {
            "passage_id": "BUR-001::ELIGIBILITY::CGPA_MIN",
            "document_id": "BUR-001",
            "document_title": "Test",
            "version": "v1.0",
            "format": "PDF",
            "page_number": 1,
            "row_number": None,
            "section": "ELIGIBILITY::CGPA_MIN",
            "text": "CGPA 3.0",
            "publication_date": "2024-09-01",
            "effective_from": "2024-09-01",
            "effective_to": None,
            "amendment_relationship": None,
            "source_status": "approved",
        },
        {
            "passage_id": "BUR-001::ELIGIBILITY::CGPA_MIN",
            "document_id": "BUR-001",
            "document_title": "Test",
            "version": "v1.0",
            "format": "PDF",
            "page_number": 1,
            "row_number": None,
            "section": "ELIGIBILITY::CGPA_MIN",
            "text": "CGPA 3.0 duplicate",
            "publication_date": "2024-09-01",
            "effective_from": "2024-09-01",
            "effective_to": None,
            "amendment_relationship": None,
            "source_status": "approved",
        },
    ]
    records = build_passages(passages)
    assert records[0].passage_id == "BUR-001::ELIGIBILITY::CGPA_MIN"
    assert records[1].passage_id.startswith("BUR-001::ELIGIBILITY::CGPA_MIN::DUP_")


def test_pipeline_runs():
    """Test that the full ingestion pipeline runs."""
    report = run_ingestion()

    assert report["documents_discovered"] == 8
    assert report["documents_processed"] == 8
    assert report["documents_failed"] == 0
    assert report["total_passages"] > 0
    assert "passage_count_per_document" in report
    assert "BUR-001" in report["passage_count_per_document"]
    assert "BUR-004" in report["passage_count_per_document"]


def test_bur001_bur005_separate():
    """Test that BUR-001 and BUR-005 remain separate passages."""
    report = run_ingestion()

    # Find passages for BUR-001 and BUR-005
    with open("data/processed/passages.json", "r") as f:
        passages = json.load(f)

    bur001_passages = [p for p in passages if p["document_id"] == "BUR-001"]
    bur005_passages = [p for p in passages if p["document_id"] == "BUR-005"]

    assert len(bur001_passages) > 0
    assert len(bur005_passages) > 0

    # Check CGPA values
    bur001_texts = [p["text"] for p in bur001_passages]
    bur005_texts = [p["text"] for p in bur005_passages]

    assert any("3.0" in t for t in bur001_texts)
    assert any("3.5" in t for t in bur005_texts)


def test_bur002_policies_separate():
    """Test that BUR-002 deadline and late-submission are separate passages."""
    with open("data/processed/passages.json", "r") as f:
        passages = json.load(f)

    bur002_passages = [p for p in passages if p["document_id"] == "BUR-002"]

    sections = [p["section"] for p in bur002_passages]

    # Should have DEADLINE and LATE_SUBMISSION (or similar)
    assert any("DEADLINE" in s or "deadline" in s.lower() for s in sections)
    assert any("LATE" in s or "late" in s.lower() for s in sections)


def test_amendment_relationship_preserved():
    """Test that amendment relationship is preserved."""
    with open("data/processed/passages.json", "r") as f:
        passages = json.load(f)

    bur005_passages = [p for p in passages if p["document_id"] == "BUR-005"]

    for p in bur005_passages:
        assert p["amendment_relationship"] == "partial_amendment_of::BUR-001"


def test_no_award_amount():
    """Test that no award amount is introduced."""
    with open("data/processed/passages.json", "r") as f:
        passages = json.load(f)

    for p in passages:
        text_lower = p["text"].lower()
        assert "award amount" not in text_lower
        assert "bursary amount" not in text_lower


def test_idempotent_ingestion():
    """Test that re-running ingestion produces identical passage IDs."""
    # Run once
    report1 = run_ingestion()
    with open("data/processed/passages.json", "r") as f:
        passages1 = [p["passage_id"] for p in json.load(f)]

    # Run again
    report2 = run_ingestion()
    with open("data/processed/passages.json", "r") as f:
        passages2 = [p["passage_id"] for p in json.load(f)]

    assert passages1 == passages2, "Passage IDs should be identical on re-run"


def test_output_files_exist():
    """Test that all required output files are created."""
    report = run_ingestion()

    assert os.path.exists("data/processed/normalized_documents.json")
    assert os.path.exists("data/processed/passages.json")
    assert os.path.exists("data/processed/ingestion_report.json")


def test_ingestion_report_structure():
    """Test ingestion report has all required fields."""
    report = run_ingestion()

    required_fields = [
        "documents_discovered",
        "documents_processed",
        "documents_failed",
        "total_passages",
        "passage_count_per_document",
        "documents_processed_details",
        "failed_documents",
        "extraction_errors",
        "extraction_warnings",
        "duplicate_passage_ids",
        "unresolved_references",
        "amendment_relationships_preserved",
    ]

    for field in required_fields:
        assert field in report, f"Missing field: {field}"


if __name__ == "__main__":
    # Run all tests
    test_pdf_extraction()
    test_csv_extraction()
    test_manifest_parsing()
    test_pdf_content_parsing()
    test_csv_content_parsing()
    test_passage_id_generation()
    test_passage_builder_uniqueness()
    test_pipeline_runs()
    test_bur001_bur005_separate()
    test_bur002_policies_separate()
    test_amendment_relationship_preserved()
    test_no_award_amount()
    test_idempotent_ingestion()
    test_output_files_exist()
    test_ingestion_report_structure()
    print("All tests passed!")