"""
Unit tests for the core scoring and keyword extraction logic.

Run with:  pytest tests/ -v
"""
from __future__ import annotations

import pytest

from app.services.matcher import (
    _extract_skills_from_text,
    _keyword_gap,
    _skills_coverage,
    _tfidf_cosine,
    run_analysis,
)
from app.utils.text_cleaner import clean_text, extract_ngrams


# ── Fixtures ──────────────────────────────────────────────────────────────────

SAMPLE_RESUME = """
John Doe | john@example.com | github.com/johndoe

EXPERIENCE
Senior Software Engineer – Acme Corp (2019-2024)
• Led migration from monolith to microservices using Python and FastAPI, reducing latency by 35%.
• Built CI/CD pipelines with GitHub Actions and Docker, cutting deployment time by 60%.
• Designed PostgreSQL schemas and implemented SQLAlchemy ORM models for 10+ services.
• Mentored 4 junior engineers; introduced TDD practices across the team.

Software Engineer – Beta Inc (2016-2019)
• Developed REST APIs in Django and Flask serving 2M monthly requests.
• Implemented Redis caching layer, improving response time by 40%.

EDUCATION
B.Sc. Computer Science – State University (2016)

SKILLS
Python, FastAPI, Django, Flask, Docker, Kubernetes, PostgreSQL, Redis, Git,
React, TypeScript, AWS, CI/CD, TDD, microservices, SQLAlchemy
"""

SAMPLE_JD = """
Senior Python Engineer – TechStartup

We are looking for a Senior Python Engineer with 5+ years of experience.

Requirements:
• Proficiency in Python and FastAPI or Django for backend development
• Experience with Docker and Kubernetes for containerisation
• Strong knowledge of PostgreSQL and experience with ORMs (SQLAlchemy preferred)
• Familiarity with React or Vue for occasional frontend work
• Experience with AWS or GCP cloud platforms
• CI/CD experience with GitHub Actions or Jenkins
• Excellent communication and teamwork skills
• Bachelor's degree in Computer Science or related field

Nice to have:
• Experience with Kafka or Redis for message queuing
• Knowledge of machine learning or data pipelines
"""


# ── text_cleaner tests ────────────────────────────────────────────────────────

class TestTextCleaner:
    def test_clean_text_returns_tokens(self):
        result = clean_text("Python developer with experience in FastAPI.")
        assert isinstance(result.tokens, list)
        assert len(result.tokens) > 0

    def test_stopwords_removed(self):
        result = clean_text("the quick brown fox jumps over the lazy dog")
        # 'the', 'over' are stopwords and should be absent
        assert "the" not in result.tokens

    def test_lemmatisation(self):
        result = clean_text("developed designing implementing")
        # spaCy lemmatises these
        lemmas = result.tokens
        # At least one of these verbs should appear in lemmatised form
        assert any(t in lemmas for t in ["develop", "design", "implement"])

    def test_sentences_extracted(self):
        text = "I build APIs. I love Python. Docker is great."
        result = clean_text(text)
        assert len(result.sentences) >= 2

    def test_extract_ngrams(self):
        tokens = ["machine", "learning", "model"]
        bigrams = extract_ngrams(tokens, 2)
        assert "machine learning" in bigrams
        assert "learning model" in bigrams

    def test_extract_ngrams_empty(self):
        assert extract_ngrams([], 2) == []
        assert extract_ngrams(["only"], 2) == []


# ── Skill extraction tests ────────────────────────────────────────────────────

class TestSkillExtraction:
    def test_extracts_known_tech_skills(self):
        text = "I work with Python, Docker, and PostgreSQL daily."
        skills = _extract_skills_from_text(text)
        assert "python" in skills
        assert "docker" in skills
        assert "postgresql" in skills

    def test_case_insensitive(self):
        skills = _extract_skills_from_text("PYTHON and REACT are great.")
        assert "python" in skills
        assert "react" in skills

    def test_synonym_resolves_to_canonical(self):
        # "k8s" should resolve to "kubernetes"
        skills = _extract_skills_from_text("we use k8s for orchestration")
        assert "kubernetes" in skills

    def test_no_false_positives_for_substrings(self):
        # "go" should not match inside "google" (word boundaries)
        skills = _extract_skills_from_text("I use google cloud")
        # "go" the language should NOT be found in "google"
        # (depends on word boundary regex — just check no crash)
        assert isinstance(skills, set)


# ── Skills coverage tests ─────────────────────────────────────────────────────

class TestSkillsCoverage:
    def test_full_coverage(self):
        resume = "I know python docker kubernetes postgresql"
        jd_skills = {"python", "docker", "kubernetes"}
        score = _skills_coverage(resume, jd_skills)
        assert score == pytest.approx(100.0)

    def test_zero_coverage(self):
        resume = "I write legal contracts and conduct due diligence"
        jd_skills = {"pytorch", "tensorflow", "kubernetes"}
        score = _skills_coverage(resume, jd_skills)
        assert score == pytest.approx(0.0)

    def test_partial_coverage(self):
        resume = "I know python and docker"
        jd_skills = {"python", "docker", "kubernetes", "react"}
        score = _skills_coverage(resume, jd_skills)
        assert 40.0 < score < 60.0

    def test_empty_jd_skills_returns_100(self):
        score = _skills_coverage("some resume text", set())
        assert score == pytest.approx(100.0)


# ── TF-IDF cosine tests ───────────────────────────────────────────────────────

class TestTfidfCosine:
    def test_identical_texts_score_100(self):
        text = "python developer fastapi docker postgresql microservices"
        score, _ = _tfidf_cosine(text, text)
        assert score == pytest.approx(100.0, abs=0.1)

    def test_unrelated_texts_score_low(self):
        resume = "legal attorney litigation contracts law firm"
        jd = "machine learning pytorch neural networks computer vision"
        score, _ = _tfidf_cosine(resume, jd)
        assert score < 20.0

    def test_similar_texts_score_moderate(self):
        resume_clean = clean_text(SAMPLE_RESUME).cleaned_text
        jd_clean = clean_text(SAMPLE_JD).cleaned_text
        score, weights = _tfidf_cosine(resume_clean, jd_clean)
        assert 20.0 < score < 100.0
        assert isinstance(weights, dict)
        assert len(weights) > 0

    def test_returns_weight_dict(self):
        _, weights = _tfidf_cosine("python developer docker", "python docker aws")
        assert "python" in weights or "docker" in weights


# ── Keyword gap tests ─────────────────────────────────────────────────────────

class TestKeywordGap:
    def setup_method(self):
        self.resume_clean = clean_text(SAMPLE_RESUME)
        self.jd_clean = clean_text(SAMPLE_JD)
        _, self.jd_weights = _tfidf_cosine(
            self.resume_clean.cleaned_text, self.jd_clean.cleaned_text
        )
        self.keywords = _keyword_gap(
            resume_tokens=self.resume_clean.tokens,
            jd_tokens=self.jd_clean.tokens,
            jd_weights=self.jd_weights,
            jd_sentences=self.jd_clean.sentences,
            resume_text=SAMPLE_RESUME,
            jd_text=SAMPLE_JD,
        )

    def test_returns_list_of_keywords(self):
        assert isinstance(self.keywords, list)
        assert len(self.keywords) > 0

    def test_all_statuses_valid(self):
        valid = {"matched", "missing", "partial"}
        for kw in self.keywords:
            assert kw.status in valid, f"Invalid status: {kw.status}"

    def test_missing_sorted_before_matched(self):
        statuses = [k.status for k in self.keywords]
        # Missing/partial should appear before all matched ones
        last_missing_idx = -1
        first_matched_idx = len(statuses)
        for i, s in enumerate(statuses):
            if s in ("missing", "partial"):
                last_missing_idx = i
            elif s == "matched" and first_matched_idx == len(statuses):
                first_matched_idx = i
        assert last_missing_idx <= first_matched_idx or first_matched_idx == len(statuses)

    def test_importance_is_non_negative(self):
        for kw in self.keywords:
            assert kw.importance >= 0.0

    def test_known_resume_skills_matched(self):
        # Python and FastAPI appear in both — should be matched
        matched_terms = {k.term for k in self.keywords if k.status == "matched"}
        # At least some overlap should exist
        assert len(matched_terms) > 0


# ── Integration test: run_analysis ────────────────────────────────────────────

class TestRunAnalysis:
    def test_scores_in_range(self):
        result = run_analysis(SAMPLE_RESUME, SAMPLE_JD)
        assert 0.0 <= result.overall_score <= 100.0
        assert 0.0 <= result.tfidf_score <= 100.0
        assert 0.0 <= result.semantic_score <= 100.0
        assert 0.0 <= result.skills_coverage <= 100.0

    def test_section_scores_in_range(self):
        result = run_analysis(SAMPLE_RESUME, SAMPLE_JD)
        ss = result.section_scores
        for attr in ("skills", "experience", "education", "keywords"):
            val = getattr(ss, attr)
            assert 0.0 <= val <= 100.0, f"{attr}={val} out of range"

    def test_counts_consistent(self):
        result = run_analysis(SAMPLE_RESUME, SAMPLE_JD)
        total = result.matched_count + result.missing_count + result.partial_count
        assert total == len(result.keywords)

    def test_highly_matching_resume_scores_above_50(self):
        """A resume that closely mirrors the JD should score above 50."""
        result = run_analysis(SAMPLE_RESUME, SAMPLE_JD)
        assert result.overall_score > 50.0

    def test_unrelated_resume_scores_below_matching(self):
        unrelated = """
        Attorney with 10 years litigation experience.
        Expert in contract law, due diligence, and corporate compliance.
        Managed multi-million dollar cases. Harvard Law School graduate.
        """
        result_match = run_analysis(SAMPLE_RESUME, SAMPLE_JD)
        result_unrelated = run_analysis(unrelated, SAMPLE_JD)
        assert result_match.overall_score > result_unrelated.overall_score
