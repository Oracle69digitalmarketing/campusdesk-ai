"""Text extraction from PDF and CSV files."""

import csv
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path: Path) -> Dict[str, Any]:
    """Extract text from a PDF file.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Dictionary containing extracted text, page count, and any errors.
    """
    result = {
        "pages": [],
        "page_count": 0,
        "extraction_errors": [],
        "full_text": "",
    }

    try:
        reader = PdfReader(str(pdf_path))
        result["page_count"] = len(reader.pages)

        for page_num, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text()

                # Fallback: if pypdf returns empty text, try to extract from raw content stream
                if not text or text.strip() == "":
                    text = _extract_text_from_page(page)

                if text is None:
                    text = ""
                # Normalize whitespace
                text = re.sub(r'\s+', ' ', text).strip()
                result["pages"].append({
                    "page_number": page_num,
                    "text": text,
                })
                result["full_text"] += text + "\n"
            except Exception as e:
                result["extraction_errors"].append({
                    "page": page_num,
                    "error": str(e),
                })
    except Exception as e:
        result["extraction_errors"].append({
            "page": "all",
            "error": f"Failed to open PDF: {e}",
        })

    return result


def _extract_text_from_page(page) -> str:
    """Extract text from a page's content stream.

    Args:
        page: pypdf PageObject.

    Returns:
        Extracted text or empty string.
    """
    try:
        if '/Contents' not in page:
            return ""

        contents = page['/Contents']
        if contents is None:
            return ""

        # Handle single stream or array of streams
        if hasattr(contents, 'get_data'):
            stream_data = contents.get_data()
            if stream_data:
                return _decode_stream(stream_data)
            return ""

        if isinstance(contents, list):
            parts = []
            for content in contents:
                if hasattr(content, 'get_data'):
                    stream_data = content.get_data()
                    text = _decode_stream(stream_data)
                    if text:
                        parts.append(text)
            return " ".join(parts)

        return ""
    except Exception:
        return ""


def _decode_stream(stream_data: bytes) -> str:
    """Decode a single content stream."""
    try:
        text = stream_data.decode('utf-8', errors='replace')
        text_parts = []

        # Extract text from parentheses in Tj/TJ operators
        paren_pattern = re.compile(r'\(([^)]*)\)')
        for match in paren_pattern.finditer(text):
            text_parts.append(match.group(1))

        return " ".join(text_parts) if text_parts else ""
    except Exception:
        return ""


def extract_text_from_csv(csv_path: Path) -> Dict[str, Any]:
    """Extract text from a CSV file.

    Args:
        csv_path: Path to the CSV file.

    Returns:
        Dictionary containing headers, rows, and any errors.
    """
    result = {
        "headers": [],
        "rows": [],
        "row_count": 0,
        "extraction_errors": [],
    }

    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            result["headers"] = reader.fieldnames or []
            for row_num, row in enumerate(reader, start=1):
                # Normalize whitespace in each field
                normalized_row = {}
                for key, value in row.items():
                    if value is not None:
                        normalized_row[key] = re.sub(r'\s+', ' ', str(value)).strip()
                    else:
                        normalized_row[key] = ""
                result["rows"].append({
                    "row_number": row_num,
                    "data": normalized_row,
                })
        result["row_count"] = len(result["rows"])
    except Exception as e:
        result["extraction_errors"].append({
            "row": "all",
            "error": f"Failed to read CSV: {e}",
        })

    return result


def normalize_text(text: str) -> str:
    """Normalize whitespace and text encoding without changing meaning.

    Args:
        text: Raw text to normalize.

    Returns:
        Normalized text.
    """
    if not text:
        return ""
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    # Strip leading/trailing whitespace
    text = text.strip()
    return text