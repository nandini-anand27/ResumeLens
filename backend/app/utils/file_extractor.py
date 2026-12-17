"""
Text extraction from uploaded files.

Supported formats
-----------------
- PDF  → pdfplumber (primary) with PyMuPDF fallback
- DOCX → python-docx
- TXT  → direct decode
"""
from __future__ import annotations

import io
from pathlib import Path

from fastapi import HTTPException, UploadFile


ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _extract_pdf(data: bytes) -> str:
    """
    Extract text from a PDF byte stream.
    Uses pdfplumber first (better layout handling), falls back to PyMuPDF.
    """
    try:
        import pdfplumber

        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        text = "\n".join(pages).strip()
        if text:
            return text
    except Exception:
        pass

    # PyMuPDF fallback
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype="pdf")
        pages = [page.get_text() for page in doc]
        return "\n".join(pages).strip()
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not parse PDF: {exc}") from exc


def _extract_docx(data: bytes) -> str:
    """Extract text from a DOCX byte stream."""
    try:
        from docx import Document

        doc = Document(io.BytesIO(data))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also capture text in tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return "\n".join(paragraphs)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not parse DOCX: {exc}") from exc


def _extract_txt(data: bytes) -> str:
    """Decode plain-text bytes, trying UTF-8 then latin-1."""
    for encoding in ("utf-8", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise HTTPException(status_code=422, detail="Could not decode text file.")


async def extract_text_from_upload(file: UploadFile, max_bytes: int) -> tuple[str, str]:
    """
    Read an uploaded file and return (extracted_text, source_type).

    Parameters
    ----------
    file      : FastAPI UploadFile
    max_bytes : maximum allowed file size in bytes

    Returns
    -------
    (text, source)  where source is "pdf" | "docx" | "txt"
    """
    # Validate extension
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{suffix}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    data = await file.read()

    # Validate size
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {max_bytes // (1024*1024)} MB limit.",
        )

    if suffix == ".pdf":
        return _extract_pdf(data), "pdf"
    if suffix == ".docx":
        return _extract_docx(data), "docx"
    return _extract_txt(data), "txt"
