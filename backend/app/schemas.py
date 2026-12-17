"""
Pydantic v2 request/response schemas.
These are separate from the ORM models intentionally — the API surface
stays stable even if the DB schema evolves.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


# ── Shared leaf types ─────────────────────────────────────────────────────────

KeywordStatus = Literal["matched", "missing", "partial"]
SuggestionType = Literal["bullet_rewrite", "summary", "keyword_tip", "cover_letter"]


class KeywordResult(BaseModel):
    term: str
    status: KeywordStatus
    importance: float = Field(ge=0.0)
    jd_context: list[str] = Field(default_factory=list)
    matched_as: str | None = None


class SectionScores(BaseModel):
    skills: float = Field(ge=0.0, le=100.0)
    experience: float = Field(ge=0.0, le=100.0)
    education: float = Field(ge=0.0, le=100.0)
    keywords: float = Field(ge=0.0, le=100.0)


class ComponentScores(BaseModel):
    tfidf: float = Field(ge=0.0, le=100.0)
    semantic: float = Field(ge=0.0, le=100.0)
    skills_coverage: float = Field(ge=0.0, le=100.0)


class SuggestionItem(BaseModel):
    suggestion_type: SuggestionType
    keyword: str | None = None
    original_text: str | None = None
    suggested_text: str


# ── Request bodies ────────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=50, description="Plain-text resume content")
    jd_text: str = Field(..., min_length=50, description="Plain-text job description")

    @field_validator("resume_text", "jd_text")
    @classmethod
    def strip_text(cls, v: str) -> str:
        return v.strip()


class SuggestRequest(BaseModel):
    resume_text: str = Field(..., min_length=50)
    jd_text: str = Field(..., min_length=50)
    missing_keywords: list[str] = Field(default_factory=list)
    analysis_id: str | None = None   # if provided, suggestions are persisted


# ── Response bodies ───────────────────────────────────────────────────────────

class ExtractResponse(BaseModel):
    text: str
    char_count: int
    word_count: int
    source: str    # "pdf" | "docx" | "txt" | "paste"


class AnalyzeResponse(BaseModel):
    analysis_id: str
    overall_score: float = Field(ge=0.0, le=100.0)
    section_scores: SectionScores
    component_scores: ComponentScores
    keywords: list[KeywordResult]
    matched_count: int
    missing_count: int
    partial_count: int
    llm_enabled: bool
    created_at: datetime


class SuggestResponse(BaseModel):
    analysis_id: str | None
    suggestions: list[SuggestionItem]
    llm_used: bool


class HistoryItem(BaseModel):
    analysis_id: str
    created_at: datetime
    overall_score: float
    matched_count: int
    missing_count: int
    resume_snippet: str
    jd_snippet: str


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int


class HealthResponse(BaseModel):
    status: str
    llm_provider: str
    llm_enabled: bool
    db: str
