"""Main ingestion pipeline orchestration."""

import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import asdict

from app.ingestion.extractor import extract_text_from_pdf, extract_text_from_csv
from app.ingestion.parser import parse_manifest, parse_pdf_content, parse_csv_content
from app.ingestion.passage_builder import build_passages, PassageRecord


def run_ingestion(
    raw_dir: Path = Path("data/raw"),
    manifest_path: Path = Path("data/manifests/bursary_source_manifest.json"),
    processed_dir: Path = Path("data/processed"),
) -> Dict[str, Any]:
    """Run the complete ingestion pipeline.

    Args:
        raw_dir: Directory containing raw source documents.
        manifest_path: Path to the source manifest JSON.
        processed_dir: Directory to write processed output files.

    Returns:
        Ingestion report dictionary.
    """
    # Ensure output directory exists
    processed_dir.mkdir(parents=True, exist_ok=True)

    # Parse manifest
    documents = parse_manifest(manifest_path)

    # Track results
    processed_documents = []
    failed_documents = []
    all_passages = []
    ingestion_errors = []
    ingestion_warnings = []

    # Process each document
    for doc_meta in documents:
        file_path = raw_dir / doc_meta.filename

        if not file_path.exists():
            error_msg = f"File not found: {file_path}"
            failed_documents.append({
                "document_id": doc_meta.document_id,
                "filename": doc_meta.filename,
                "error": error_msg,
            })
            ingestion_errors.append(error_msg)
            continue

        try:
            if doc_meta.format == "PDF":
                extraction = extract_text_from_pdf(Path(file_path))
                if extraction["extraction_errors"]:
                    for err in extraction["extraction_errors"]:
                        ingestion_warnings.append(
                            f"{doc_meta.document_id}: {err.get('page', 'unknown')} - {err.get('error', 'unknown')}"
                        )

                passages = parse_pdf_content(doc_meta, {
                    "pages": extraction["pages"],
                    "page_count": extraction["page_count"],
                })
            elif doc_meta.format == "CSV":
                extraction = extract_text_from_csv(Path(file_path))
                if extraction["extraction_errors"]:
                    for err in extraction["extraction_errors"]:
                        ingestion_errors.append(
                            f"{doc_meta.document_id}: {err.get('error', 'unknown')}"
                        )
                passages = parse_csv_content(doc_meta, extraction)
            else:
                ingestion_warnings.append(f"{doc_meta.document_id}: Unsupported format {doc_meta.format}")
                passages = []

            # Add passages to global list
            all_passages.extend(passages)

            processed_documents.append({
                "document_id": doc_meta.document_id,
                "title": doc_meta.title,
                "version": doc_meta.version,
                "format": doc_meta.format,
                "publication_date": doc_meta.publication_date,
                "page_count": len(extraction.get("pages", [])) if doc_meta.format == "PDF" else 0,
                "row_count": len(extraction.get("rows", [])) if doc_meta.format == "CSV" else 0,
                "extraction_errors": extraction.get("extraction_errors", []),
            })

        except Exception as e:
            error_msg = f"Failed to process {doc_meta.document_id}: {str(e)}"
            failed_documents.append({
                "document_id": doc_meta.document_id,
                "filename": doc_meta.filename,
                "error": error_msg,
            })
            ingestion_errors.append(error_msg)

    # Build stable passage records
    try:
        passage_records = build_passages(all_passages)
    except ValueError as e:
        ingestion_errors.append(f"Passage ID conflict: {e}")
        return {"error": "Failed to build passages", "details": str(e)}

    # Check for duplicate passage IDs
    passage_ids = [p.passage_id for p in passage_records]
    duplicate_ids = [pid for pid in passage_ids if passage_ids.count(pid) > 1]
    duplicate_ids = sorted(set(duplicate_ids))
    if duplicate_ids:
        ingestion_errors.append(f"Duplicate passage IDs: {duplicate_ids}")

    # Build normalized documents output
    normalized_docs = []
    for doc in processed_documents:
        normalized_docs.append({
            "document_id": doc["document_id"],
            "title": doc["title"],
            "version": doc["version"],
            "format": doc["format"],
            "publication_date": doc["publication_date"],
            "page_count": doc["page_count"],
            "row_count": doc["row_count"],
            "extraction_errors": doc["extraction_errors"],
        })

    # Count passages per document
    passage_count_per_doc = {}
    for p in passage_records:
        passage_count_per_doc[p.document_id] = passage_count_per_doc.get(p.document_id, 0) + 1

    # Build amendment relationships report (from manifest docs)
    amendment_relationships = []
    for doc_meta in documents:
        if doc_meta.amendment_relationship:
            amendment_relationships.append({
                "document_id": doc_meta.document_id,
                "relationship": doc_meta.amendment_relationship,
            })

    # Build report
    report = {
        "ingestion_timestamp": os.environ.get("INGESTION_TIMESTAMP", ""),
        "documents_discovered": len(documents),
        "documents_processed": len(processed_documents),
        "documents_failed": len(failed_documents),
        "total_passages": len(passage_records),
        "passage_count_per_document": passage_count_per_doc,
        "documents_processed_details": processed_documents,
        "failed_documents": failed_documents,
        "extraction_errors": ingestion_errors,
        "extraction_warnings": ingestion_warnings,
        "duplicate_passage_ids": list(duplicate_ids),
        "unresolved_references": [],
        "amendment_relationships_preserved": amendment_relationships,
    }

    # Write outputs
    _write_json(processed_dir / "normalized_documents.json", normalized_docs)
    _write_json(processed_dir / "passages.json", [asdict(p) for p in passage_records])
    _write_json(processed_dir / "ingestion_report.json", report)

    return report


def _write_json(path: Path, data: Any) -> None:
    """Write JSON data to file with consistent formatting."""
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    import os
    report = run_ingestion()
    print(json.dumps(report, indent=2))