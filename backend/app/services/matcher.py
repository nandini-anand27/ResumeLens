"""
Core matching engine: TF-IDF + semantic cosine similarity + skills coverage.

Scoring formula
---------------
  final_score = w_keyword  * tfidf_score
              + w_semantic * semantic_score
              + w_skills   * skills_coverage_score

All component scores are in [0, 100].

Cosine similarity mathematics
------------------------------
Given two vectors A and B:

    cosine_sim(A, B) = (A · B) / (||A|| · ||B||)

where · is the dot product and ||·|| is the L2 norm.

For TF-IDF vectors:
  - Each document is represented as a sparse vector in vocabulary space.
  - Dimensions with higher TF-IDF weight correspond to terms that are
    frequent in this document but rare across the corpus (discriminative).
  - Cosine similarity is 1 when the vectors are parallel (identical term
    distribution) and 0 when they are orthogonal (no shared terms).

For sentence embeddings:
  - Each document is mapped to a 384-dimensional dense vector by
    all-MiniLM-L6-v2.
  - Similarity is computed the same way; a score > 0.7 is typically
    considered "semantically similar".
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import NamedTuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import get_settings
from app.utils.skills_dict import ALL_SKILLS, GENERIC_TERMS, REVERSE_SYNONYMS, SYNONYMS
from app.utils.text_cleaner import clean_text, extract_ngrams


settings = get_settings()


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class KeywordMatch:
    term: str
    status: str          # "matched" | "missing" | "partial"
    importance: float    # JD frequency × TF-IDF weight (higher = more important)
    jd_context: list[str] = field(default_factory=list)
    matched_as: str | None = None   # the synonym that matched, if partial


@dataclass
class SectionScores:
    skills: float = 0.0
    experience: float = 0.0
    education: float = 0.0
    keywords: float = 0.0


class MatchResult(NamedTuple):
    overall_score: float
    tfidf_score: float
    semantic_score: float
    skills_coverage: float
    section_scores: SectionScores
    keywords: list[KeywordMatch]
    matched_count: int
    missing_count: int
    partial_count: int


# ── TF-IDF similarity ─────────────────────────────────────────────────────────

def _tfidf_cosine(resume_clean: str, jd_clean: str) -> tuple[float, dict[str, float]]:
    """
    Compute the keyword-level TF-IDF similarity between resume and JD.

    Two signals are blended (40% cosine, 60% frequency-weighted coverage):

    1. Classic TF-IDF cosine similarity:
           cos(A, B) = (A · B) / (||A|| · ||B||)
       A and B are the TF-IDF vectors of the resume and JD.  This measures
       how similar the two term distributions are, but it is diluted when
       the resume is much longer than the JD (many resume-only dimensions
       inflate ||A|| without contributing to A · B).

    2. JD-term coverage weighted by term frequency in the JD:
           cov = Σ_{t ∈ JD} tf_t · 1[t present in resume] / Σ_{t ∈ JD} tf_t
       Frequency weighting emphasises requirements the JD repeats
       ("python", "docker", …) and de-emphasises one-off phrases such as
       the company name or "senior python engineer", which an IDF-based
       weighting would otherwise dominate.

    Returns
    -------
    (similarity_score_0_to_100, jd_term_weights)
        jd_term_weights maps each JD vocabulary term → its TF-IDF weight,
        used later for importance ranking.
    """
    # Fit vectoriser on both documents so vocabulary covers both
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),   # uni- and bi-grams
        min_df=1,
        sublinear_tf=True,    # use 1 + log(tf) instead of raw tf
    )
    tfidf_matrix = vectorizer.fit_transform([resume_clean, jd_clean])

    # tfidf_matrix shape: (2, vocab_size)
    # Row 0 = resume vector, row 1 = JD vector
    resume_vec = tfidf_matrix[0]
    jd_vec = tfidf_matrix[1]

    # cosine_similarity returns a (1, 1) matrix; extract scalar
    cos: float = float(cosine_similarity(resume_vec, jd_vec)[0][0])

    # Build term → JD weight mapping for importance scoring
    feature_names = vectorizer.get_feature_names_out()
    jd_array = jd_vec.toarray()[0]
    jd_weights: dict[str, float] = {
        feature_names[i]: float(jd_array[i])
        for i in range(len(feature_names))
        if jd_array[i] > 0
    }

    # ── JD-term coverage against the resume ────────────────────────
    # Frequency weights come from a second, IDF-free fit so that terms the
    # JD repeats count more than one-off phrases (see docstring above).
    tf_vectorizer = TfidfVectorizer(
        ngram_range=(1, 2), min_df=1, use_idf=False, norm=None, sublinear_tf=False
    )
    tf_matrix = tf_vectorizer.fit_transform([resume_clean, jd_clean])
    tf_names = tf_vectorizer.get_feature_names_out()
    jd_tf = tf_matrix[1].toarray()[0]

    present = tf_matrix[0].toarray()[0] > 0
    total_tf = 0.0
    hit_tf = 0.0
    for i, name in enumerate(tf_names):
        if jd_tf[i] <= 0:
            continue
        # Unigrams only: bi-grams reconstructed from the cleaned token
        # stream produce many incidental pairs ("queue machine") that
        # would dilute the coverage signal.
        if " " in name:
            continue
        total_tf += float(jd_tf[i])
        if present[i]:
            hit_tf += float(jd_tf[i])

    coverage = hit_tf / total_tf if total_tf > 0 else 0.0

    blended = 0.4 * cos + 0.6 * coverage
    return blended * 100.0, jd_weights


# ── Semantic similarity ───────────────────────────────────────────────────────

_embedding_model = None   # lazy-loaded to avoid import-time GPU init


def _get_embedding_model():
    """Lazy-load sentence-transformers model (cached globally)."""
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def _semantic_cosine(resume_text: str, jd_text: str) -> float:
    """
    Compute semantic cosine similarity using sentence-transformers.

    all-MiniLM-L6-v2 encodes text into a 384-d unit vector.
    Cosine similarity between two unit vectors equals their dot product.

    Returns similarity in [0, 100].
    """
    model = _get_embedding_model()

    # Truncate to 512 tokens to stay within model context window
    # (rough truncation on words; tokeniser handles exact limits internally)
    resume_trunc = " ".join(resume_text.split()[:400])
    jd_trunc = " ".join(jd_text.split()[:400])

    embeddings = model.encode([resume_trunc, jd_trunc], normalize_embeddings=True)
    # normalize_embeddings=True means cosine_sim = dot product
    sim: float = float(np.dot(embeddings[0], embeddings[1]))

    # Clamp to [0, 1] (can be slightly negative due to float precision)
    sim = max(0.0, min(1.0, sim))
    return sim * 100.0


# ── Skill extraction ──────────────────────────────────────────────────────────

def _extract_skills_from_text(text: str) -> set[str]:
    """
    Find ALL_SKILLS and known synonyms that appear in `text`.
    Checks uni-grams and multi-word skills via substring search.
    """
    text_lower = text.lower()
    found: set[str] = set()

    # Direct multi-word skills first (e.g. "machine learning")
    for skill in ALL_SKILLS:
        # Use word-boundary-aware check
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.add(skill)

    # Check synonyms → resolve to canonical
    for synonym, canonical in REVERSE_SYNONYMS.items():
        pattern = r"\b" + re.escape(synonym) + r"\b"
        if re.search(pattern, text_lower):
            found.add(canonical)

    return found


def _skills_coverage(resume_text: str, jd_skills: set[str]) -> float:
    """
    Fraction of JD skills covered by the resume, as a 0–100 score.
    Partial (synonym) matches count as 0.5.
    """
    if not jd_skills:
        return 100.0   # no skills demanded → perfect by definition

    resume_skills = _extract_skills_from_text(resume_text)
    score = 0.0
    for skill in jd_skills:
        if skill in resume_skills:
            score += 1.0
        else:
            # Check if any synonym of this skill is in the resume
            synonyms = SYNONYMS.get(skill, [])
            if any(syn in resume_text.lower() for syn in synonyms):
                score += 0.5

    return (score / len(jd_skills)) * 100.0


# ── Keyword gap analysis ──────────────────────────────────────────────────────

def _keyword_gap(
    resume_tokens: list[str],
    jd_tokens: list[str],
    jd_weights: dict[str, float],
    jd_sentences: list[str],
    resume_text: str,
    jd_text: str,
) -> list[KeywordMatch]:
    """
    Classify every meaningful JD keyword as matched / missing / partial.

    Importance score = JD term frequency (uni- and bi-grams), optionally
    boosted by the term's TF-IDF weight.  Frequency is the dominant factor:
    terms the JD repeats are what an ATS weights most, while one-off
    phrases ("TechStartup", "senior python") should not outrank them.

    Context extraction: find the JD sentence(s) containing the term.
    """
    # Build a frequency map for jd tokens (unigrams)
    jd_freq: dict[str, int] = {}
    for t in jd_tokens:
        jd_freq[t] = jd_freq.get(t, 0) + 1

    # Add multi-word skills only (e.g. "machine learning").  Arbitrary
    # adjacent-token bigrams would flood the gap list with noise such as
    # "queue machine", so the curated skills dictionary gates them.
    multiword_skills = {s for s in ALL_SKILLS if " " in s}
    jd_bigrams = extract_ngrams(jd_tokens, 2)
    for bg in jd_bigrams:
        if bg in multiword_skills:
            jd_freq[bg] = jd_freq.get(bg, 0) + 1

    resume_set = set(resume_tokens)
    resume_bigrams_set = set(extract_ngrams(resume_tokens, 2))
    resume_text_lower = resume_text.lower()

    results: list[KeywordMatch] = []
    seen: set[str] = set()

    for term, freq in jd_freq.items():
        if term in seen or len(term) < 3:
            continue
        if term in GENERIC_TERMS:
            # Boilerplate ("requirement", "proficiency") is not a gap
            continue
        seen.add(term)

        importance = float(freq) * (1.0 + jd_weights.get(term, 0.0))
        # Curated skills/technology terms are the real ATS signals —
        # boost them so they rank above incidental vocabulary.
        if term in ALL_SKILLS:
            importance *= 3.0

        # Find sentences in JD containing this term
        context = [s for s in jd_sentences if term in s.lower()][:3]

        # Determine match status
        if term in resume_set or term in resume_bigrams_set:
            status = "matched"
            matched_as = None
        elif re.search(r"\b" + re.escape(term) + r"\b", resume_text_lower):
            # Raw text match (handles compound words, hyphens, etc.)
            status = "matched"
            matched_as = None
        else:
            # Check synonym match
            synonyms_for_term = SYNONYMS.get(term, [])
            # Also check if `term` is a synonym itself
            canonical = REVERSE_SYNONYMS.get(term)
            if canonical:
                synonyms_for_term = SYNONYMS.get(canonical, []) + [canonical]

            matched_syn = None
            for syn in synonyms_for_term:
                if re.search(r"\b" + re.escape(syn) + r"\b", resume_text_lower):
                    matched_syn = syn
                    break

            if matched_syn:
                status = "partial"
                matched_as = matched_syn
            else:
                status = "missing"
                matched_as = None

        results.append(
            KeywordMatch(
                term=term,
                status=status,
                importance=round(importance, 6),
                jd_context=context,
                matched_as=matched_as,
            )
        )

    # Sort: missing/partial first (most actionable), then matched;
    # within each group, highest importance first.
    results.sort(
        key=lambda k: (0 if k.status in ("missing", "partial") else 1, -k.importance)
    )
    return results


# ── Section scores ────────────────────────────────────────────────────────────

_EXPERIENCE_PATTERNS = re.compile(
    r"\b(\d+)\+?\s*(?:years?|yrs?)\b", re.IGNORECASE
)
# Date ranges such as "2016-2024" or "2019 – Present"-adjacent spans
_YEAR_RANGE = re.compile(
    r"\b((?:19|20)\d{2})\s*[-–—:to]{1,3}\s*((?:19|20)\d{2})\b", re.IGNORECASE
)
_LONE_YEARS = re.compile(r"\b((?:19|20)\d{2})\b")

# Requirement token → regex that recognises evidence of that requirement
# in a resume.  Abbreviations ("B.Sc.", "MS") are matched too because
# resumes rarely spell degree names out the way JDs do.
_EDUCATION_PATTERNS: dict[str, str] = {
    "bachelor": r"bachelor|\bb\.?\s?sc\.?\b|\bbsc\b|\bb\.?s\.?\b|\bbach(?:elor)?'s\b",
    "master": r"master|\bm\.?\s?sc\.?\b|\bmsc\b|\bmba\b|\bm\.?s\.?\b|\bmaster's\b",
    "phd": r"ph\.?d\b|doctorate|d\.?phil",
    "mba": r"\bmba\b|master",
    "degree": r"degree|bachelor|master|ph\.?d|\bbsc\b|\bmsc\b|\bmba\b|diploma|university|college",
    "diploma": r"diploma|\bb\.?\s?sc\.?\b|college",
    "certification": r"certif",   # matches certified / certification / certifications
    "certified": r"certif",
}
_EDUCATION_REQUIREMENTS = "|".join(_EDUCATION_PATTERNS.keys())


def _resume_years_of_experience(resume_lower: str) -> int:
    """
    Estimate total years of experience stated in a resume.

    Prefers explicit statements ("6+ years of experience"); falls back to
    date-range spans such as "2019-2024" and finally to the spread between
    the earliest and latest 4-digit year mentioned.
    """
    explicit = [int(y) for y in _EXPERIENCE_PATTERNS.findall(resume_lower)]
    best = max(explicit, default=0)

    span_total = 0
    for start, end in _YEAR_RANGE.findall(resume_lower):
        span_total += max(0, int(end) - int(start))
    best = max(best, span_total)

    if best == 0:
        years = [int(y) for y in _LONE_YEARS.findall(resume_lower)]
        if len(years) >= 2:
            best = max(years) - min(years)
    return best


def _section_scores(
    resume_text: str,
    jd_text: str,
    keywords: list[KeywordMatch],
) -> SectionScores:
    """
    Heuristic section-level scoring.

    - Skills     : fraction of JD skills found in resume (0-100)
    - Experience : required JD years vs. estimated resume years
    - Education  : JD education requirements for which the resume shows evidence
    - Keywords   : importance-weighted ratio of matched/partial keywords
    """
    resume_lower = resume_text.lower()
    jd_lower = jd_text.lower()

    # ── Skills score ──────────────────────────────────────────────
    jd_skills = _extract_skills_from_text(jd_text)
    skills_score = _skills_coverage(resume_text, jd_skills)

    # ── Experience score ──────────────────────────────────────────
    jd_years_matches = _EXPERIENCE_PATTERNS.findall(jd_lower)
    candidate_years = _resume_years_of_experience(resume_lower)

    if jd_years_matches:
        required_years = max(int(y) for y in jd_years_matches)
        # Full score if the candidate meets or exceeds the requirement,
        # otherwise scale proportionally (never below 10)
        exp_score = (
            min(100.0, (candidate_years / required_years) * 100.0)
            if required_years
            else 70.0
        )
        exp_score = max(10.0, exp_score)
    else:
        # No explicit year requirement → give credit for stated experience
        exp_score = 70.0 if candidate_years >= 2 else 55.0

    # ── Education score ───────────────────────────────────────────
    jd_requirements = set(re.findall(_EDUCATION_REQUIREMENTS, jd_lower))
    jd_requirements = {r for r in jd_requirements if r in _EDUCATION_PATTERNS}
    if jd_requirements:
        satisfied = sum(
            1
            for req in jd_requirements
            if re.search(_EDUCATION_PATTERNS[req], resume_lower)
        )
        edu_score = (satisfied / len(jd_requirements)) * 100.0
        # Floor at 20: text alone cannot always prove education
        edu_score = max(edu_score, 20.0)
    else:
        edu_score = 80.0   # no specific education requirement

    # ── Keywords score ────────────────────────────────────────────
    significant = [k for k in keywords if k.importance > 0.001]
    if significant:
        weighted_hits = sum(
            k.importance * (1.0 if k.status == "matched" else 0.5 if k.status == "partial" else 0.0)
            for k in significant
        )
        total_weight = sum(k.importance for k in significant)
        kw_score = (weighted_hits / total_weight) * 100.0 if total_weight else 0.0
    else:
        kw_score = 0.0

    return SectionScores(
        skills=round(skills_score, 1),
        experience=round(exp_score, 1),
        education=round(edu_score, 1),
        keywords=round(kw_score, 1),
    )


# ── Public entry point ────────────────────────────────────────────────────────

def run_analysis(resume_text: str, jd_text: str) -> MatchResult:
    """
    Run the full matching pipeline.

    Steps
    -----
    1. Clean + preprocess both texts
    2. TF-IDF cosine similarity        (keyword-level)
    3. Sentence-embedding similarity   (semantic-level)
    4. Skills coverage                 (curated dict)
    5. Weighted final score
    6. Keyword gap analysis
    7. Section scores

    Parameters
    ----------
    resume_text : str  Raw resume text
    jd_text     : str  Raw job description text

    Returns
    -------
    MatchResult  with all scores and keyword classifications
    """
    # Step 1 – preprocess
    resume_clean = clean_text(resume_text)
    jd_clean = clean_text(jd_text)

    # Step 2 – TF-IDF cosine similarity
    tfidf_score, jd_weights = _tfidf_cosine(
        resume_clean.cleaned_text, jd_clean.cleaned_text
    )

    # Step 3 – semantic cosine similarity
    semantic_score = _semantic_cosine(resume_text, jd_text)

    # Step 4 – skills coverage
    jd_skills = _extract_skills_from_text(jd_text)
    skills_cov = _skills_coverage(resume_text, jd_skills)

    # Step 5 – weighted final score
    w_kw = settings.weight_keyword
    w_sem = settings.weight_semantic
    w_sk = settings.weight_skills
    overall = (w_kw * tfidf_score) + (w_sem * semantic_score) + (w_sk * skills_cov)
    overall = round(min(100.0, max(0.0, overall)), 1)

    # Step 6 – keyword gap analysis
    keywords = _keyword_gap(
        resume_tokens=resume_clean.tokens,
        jd_tokens=jd_clean.tokens,
        jd_weights=jd_weights,
        jd_sentences=jd_clean.sentences,
        resume_text=resume_text,
        jd_text=jd_text,
    )

    # Step 7 – section scores
    section_scores = _section_scores(resume_text, jd_text, keywords)

    matched = sum(1 for k in keywords if k.status == "matched")
    missing = sum(1 for k in keywords if k.status == "missing")
    partial = sum(1 for k in keywords if k.status == "partial")

    return MatchResult(
        overall_score=overall,
        tfidf_score=round(tfidf_score, 1),
        semantic_score=round(semantic_score, 1),
        skills_coverage=round(skills_cov, 1),
        section_scores=section_scores,
        keywords=keywords,
        matched_count=matched,
        missing_count=missing,
        partial_count=partial,
    )
