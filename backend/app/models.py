"""
SQLAlchemy ORM models.

Tables
------
analyses        One row per resume ↔ JD analysis run.
keywords        Individual keyword results linked to an analysis.
suggestions     GenAI suggestion blocks linked to an analysis.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_uuid() -> str:
    return str(uuid.uuid4())


class Analysis(Base):
    """
    Stores the top-level result of one resume ↔ JD matching run.
    The resume and JD texts are stored here so the full record is
    self-contained; they are never written to disk outside this DB.
    """
    __tablename__ = "analyses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, index=True
    )

    # ── Input snapshot (processed in-memory; stored only in DB) ──
    resume_snippet: Mapped[str] = mapped_column(Text, default="")   # first 500 chars
    jd_snippet: Mapped[str] = mapped_column(Text, default="")       # first 500 chars

    # ── Composite ATS score ───────────────────────────────────────
    overall_score: Mapped[float] = mapped_column(Float, default=0.0)

    # ── Section scores (0-100) ────────────────────────────────────
    score_skills: Mapped[float] = mapped_column(Float, default=0.0)
    score_experience: Mapped[float] = mapped_column(Float, default=0.0)
    score_education: Mapped[float] = mapped_column(Float, default=0.0)
    score_keywords: Mapped[float] = mapped_column(Float, default=0.0)

    # ── Raw component scores ──────────────────────────────────────
    tfidf_score: Mapped[float] = mapped_column(Float, default=0.0)
    semantic_score: Mapped[float] = mapped_column(Float, default=0.0)
    skills_coverage: Mapped[float] = mapped_column(Float, default=0.0)

    # ── Counts ────────────────────────────────────────────────────
    matched_count: Mapped[int] = mapped_column(Integer, default=0)
    missing_count: Mapped[int] = mapped_column(Integer, default=0)
    partial_count: Mapped[int] = mapped_column(Integer, default=0)

    # ── LLM availability flag ─────────────────────────────────────
    llm_used: Mapped[bool] = mapped_column(Boolean, default=False)

    # ── Relationships ─────────────────────────────────────────────
    keywords: Mapped[list[Keyword]] = relationship(
        "Keyword", back_populates="analysis", cascade="all, delete-orphan"
    )
    suggestions: Mapped[list[Suggestion]] = relationship(
        "Suggestion", back_populates="analysis", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Analysis id={self.id} score={self.overall_score:.1f}>"


class Keyword(Base):
    """
    One keyword/skill extracted from a JD, with its match status
    relative to the resume.
    """
    __tablename__ = "keywords"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analysis_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("analyses.id", ondelete="CASCADE"), index=True
    )

    # The keyword text (lowercased)
    term: Mapped[str] = mapped_column(String(256), index=True)

    # "matched" | "missing" | "partial"
    status: Mapped[str] = mapped_column(String(16))

    # Importance rank derived from JD frequency × TF-IDF weight
    importance: Mapped[float] = mapped_column(Float, default=0.0)

    # JD sentence(s) where this term appears (JSON list of strings)
    jd_context: Mapped[list] = mapped_column(JSON, default=list)

    # Synonym/partial match text if status == "partial"
    matched_as: Mapped[str | None] = mapped_column(String(256), nullable=True)

    analysis: Mapped[Analysis] = relationship("Analysis", back_populates="keywords")

    def __repr__(self) -> str:
        return f"<Keyword '{self.term}' [{self.status}]>"


class Suggestion(Base):
    """
    One GenAI suggestion block attached to an analysis.
    type: "bullet_rewrite" | "summary" | "keyword_tip" | "cover_letter"
    """
    __tablename__ = "suggestions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    analysis_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("analyses.id", ondelete="CASCADE"), index=True
    )

    suggestion_type: Mapped[str] = mapped_column(String(32))
    keyword: Mapped[str | None] = mapped_column(String(256), nullable=True)
    original_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    suggested_text: Mapped[str] = mapped_column(Text)

    analysis: Mapped[Analysis] = relationship("Analysis", back_populates="suggestions")

    def __repr__(self) -> str:
        return f"<Suggestion [{self.suggestion_type}] analysis={self.analysis_id}>"
