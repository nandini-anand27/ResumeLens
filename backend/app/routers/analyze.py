"""
POST /api/analyze
Runs the full NLP matching pipeline and persists the result to SQLite.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db_dep
from app.models import Analysis, Keyword
from app.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    ComponentScores,
    KeywordResult,
    SectionScores,
)
from app.services.matcher import run_analysis

router = APIRouter(prefix="/api", tags=["analyze"])


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    summary="Score resume alignment with a job description",
)
async def analyze(
    body: AnalyzeRequest,
    db: AsyncSession = Depends(get_db_dep),
) -> AnalyzeResponse:
    """
    Runs the matching pipeline and returns:
    - Overall ATS-style score (0-100)
    - Section scores: skills, experience, education, keywords
    - Component scores: TF-IDF, semantic, skills coverage
    - Keyword gap analysis: matched / missing / partial keywords

    The result is persisted to the SQLite database.

    Privacy: resume and JD texts are processed in memory;
    only a 500-character snippet is stored in the DB for display purposes.
    """
    settings = get_settings()

    # Run the CPU-bound analysis (consider running in executor for production)
    result = run_analysis(body.resume_text, body.jd_text)

    # Persist to DB
    analysis_row = Analysis(
        resume_snippet=body.resume_text[:500],
        jd_snippet=body.jd_text[:500],
        overall_score=result.overall_score,
        score_skills=result.section_scores.skills,
        score_experience=result.section_scores.experience,
        score_education=result.section_scores.education,
        score_keywords=result.section_scores.keywords,
        tfidf_score=result.tfidf_score,
        semantic_score=result.semantic_score,
        skills_coverage=result.skills_coverage,
        matched_count=result.matched_count,
        missing_count=result.missing_count,
        partial_count=result.partial_count,
        llm_used=False,
    )
    db.add(analysis_row)
    await db.flush()   # get the generated ID before adding children

    # Persist keywords
    for kw in result.keywords:
        db.add(Keyword(
            analysis_id=analysis_row.id,
            term=kw.term,
            status=kw.status,
            importance=kw.importance,
            jd_context=kw.jd_context,
            matched_as=kw.matched_as,
        ))

    await db.commit()
    await db.refresh(analysis_row)

    # Build response
    return AnalyzeResponse(
        analysis_id=analysis_row.id,
        overall_score=result.overall_score,
        section_scores=SectionScores(
            skills=result.section_scores.skills,
            experience=result.section_scores.experience,
            education=result.section_scores.education,
            keywords=result.section_scores.keywords,
        ),
        component_scores=ComponentScores(
            tfidf=result.tfidf_score,
            semantic=result.semantic_score,
            skills_coverage=result.skills_coverage,
        ),
        keywords=[
            KeywordResult(
                term=k.term,
                status=k.status,
                importance=k.importance,
                jd_context=k.jd_context,
                matched_as=k.matched_as,
            )
            for k in result.keywords
        ],
        matched_count=result.matched_count,
        missing_count=result.missing_count,
        partial_count=result.partial_count,
        llm_enabled=settings.llm_enabled,
        created_at=analysis_row.created_at,
    )
