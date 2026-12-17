"""
POST /api/extract
Accepts a file upload and returns extracted plain text.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile

from app.config import Settings, get_settings
from app.schemas import ExtractResponse
from app.utils.file_extractor import extract_text_from_upload

router = APIRouter(prefix="/api", tags=["extract"])


@router.post(
    "/extract",
    response_model=ExtractResponse,
    summary="Extract text from a PDF, DOCX, or TXT file",
)
async def extract_file(
    file: UploadFile = File(..., description="Resume or JD file (PDF/DOCX/TXT)"),
    settings: Settings = Depends(get_settings),
) -> ExtractResponse:
    """
    Extract plain text from an uploaded document.

    - **file**: PDF, DOCX, or TXT file (max configurable via MAX_FILE_SIZE_MB)

    Privacy note: the file is processed entirely in memory and never written to disk.
    """
    text, source = await extract_text_from_upload(file, settings.max_file_bytes)
    words = text.split()
    return ExtractResponse(
        text=text,
        char_count=len(text),
        word_count=len(words),
        source=source,
    )
