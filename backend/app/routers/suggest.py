"""
POST /api/suggest
Calls the LLM service and optionally persists suggestions to SQLite.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_dep
from app.models import Suggestion
from app.schemas import SuggestRequest, SuggestResponse, SuggestionItem
from app.services.llm_service import generate_suggestions

router = APIRouter(prefix="/api", tags=["suggest"])


@router.post(
    "/suggest",
    response_model=SuggestResponse,
    summary="Generate AI-powered resume improvement suggestions",
)
async def suggest(
    body: SuggestRequest,
    db: AsyncSession = Depends(get_db_dep),
) -> SuggestResponse:
    """
    Generate tailored improvement suggestions using the configured LLM.

    When no LLM API key is configured the endpoint still returns useful
    rule-based tips (NLP-only mode).

    If `analysis_id` is provided, suggestions are linked to that analysis
    record in the database.
    """
    suggestions, llm_used = await generate_suggestions(
        resume_text=body.resume_text,
        jd_text=body.jd_text,
        missing_keywords=body.missing_keywords,
    )

    # Persist suggestions if an analysis_id was supplied
    if body.analysis_id:
        for s in suggestions:
            db.add(Suggestion(
                analysis_id=body.analysis_id,
                suggestion_type=s.suggestion_type,
                keyword=s.keyword,
                original_text=s.original_text,
                suggested_text=s.suggested_text,
            ))
        await db.commit()

    return SuggestResponse(
        analysis_id=body.analysis_id,
        suggestions=suggestions,
        llm_used=llm_used,
    )
