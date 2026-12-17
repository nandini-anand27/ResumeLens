"""
GET  /api/history          – paginated list of past analyses
GET  /api/history/{id}     – full detail for one analysis
DELETE /api/history/{id}   – delete one analysis record
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db_dep
from app.models import Analysis
from app.schemas import AnalyzeResponse, ComponentScores, HistoryItem, HistoryResponse, KeywordResult, SectionScores

router = APIRouter(prefix="/api", tags=["history"])


@router.get(
    "/history",
    response_model=HistoryResponse,
    summary="List past resume analyses",
)
async def list_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db_dep),
) -> HistoryResponse:
    """Return a paginated list of past analyses, newest first."""
    count_result = await db.execute(select(Analysis))
    total = len(count_result.scalars().all())

    result = await db.execute(
        select(Analysis).order_by(desc(Analysis.created_at)).offset(skip).limit(limit)
    )
    rows = result.scalars().all()

    items = [
        HistoryItem(
            analysis_id=row.id,
            created_at=row.created_at,
            overall_score=row.overall_score,
            matched_count=row.matched_count,
            missing_count=row.missing_count,
            resume_snippet=row.resume_snippet,
            jd_snippet=row.jd_snippet,
        )
        for row in rows
    ]
    return HistoryResponse(items=items, total=total)


@router.get(
    "/history/{analysis_id}",
    response_model=AnalyzeResponse,
    summary="Get full details for one analysis",
)
async def get_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db_dep),
) -> AnalyzeResponse:
    """Retrieve a full analysis record including all keywords."""
    result = await db.execute(
        select(Analysis)
        .options(selectinload(Analysis.keywords))
        .where(Analysis.id == analysis_id)
    )
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    from app.config import get_settings
    settings = get_settings()

    return AnalyzeResponse(
        analysis_id=row.id,
        overall_score=row.overall_score,
        section_scores=SectionScores(
            skills=row.score_skills,
            experience=row.score_experience,
            education=row.score_education,
            keywords=row.score_keywords,
        ),
        component_scores=ComponentScores(
            tfidf=row.tfidf_score,
            semantic=row.semantic_score,
            skills_coverage=row.skills_coverage,
        ),
        keywords=[
            KeywordResult(
                term=k.term,
                status=k.status,
                importance=k.importance,
                jd_context=k.jd_context or [],
                matched_as=k.matched_as,
            )
            for k in row.keywords
        ],
        matched_count=row.matched_count,
        missing_count=row.missing_count,
        partial_count=row.partial_count,
        llm_enabled=settings.llm_enabled,
        created_at=row.created_at,
    )


@router.delete(
    "/history/{analysis_id}",
    status_code=204,
    summary="Delete one analysis record",
)
async def delete_analysis(
    analysis_id: str,
    db: AsyncSession = Depends(get_db_dep),
) -> Response:
    """Permanently delete an analysis and its associated keywords/suggestions."""
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    row = result.scalar_one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    await db.delete(row)
    await db.commit()
    return Response(status_code=204)
