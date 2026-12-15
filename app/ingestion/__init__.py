"""Ingestion module for processing raw campus bursary documents."""

from app.ingestion.extractor import extract_text_from_pdf, extract_text_from_csv
from app.ingestion.parser import parse_manifest, parse_pdf_content, parse_csv_content
from app.ingestion.passage_builder import build_passages
from app.ingestion.pipeline import run_ingestion

__all__ = [
    "extract_text_from_pdf",
    "extract_text_from_csv",
    "parse_manifest",
    "parse_pdf_content",
    "parse_csv_content",
    "build_passages",
    "run_ingestion",
]