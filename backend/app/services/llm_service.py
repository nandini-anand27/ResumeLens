"""
Generative AI suggestion service.

Supports OpenAI, Anthropic, and Groq (OpenAI-compatible).
Gracefully degrades to NLP-only mode when no API key is configured.

Groq is recommended for free deployments — it's free, extremely fast
(sub-second responses on Llama 3), and uses the same OpenAI SDK interface.

All prompts request structured JSON output, validated before returning.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Any

from app.config import get_settings
from app.schemas import SuggestionItem

logger = logging.getLogger(__name__)

# ── Prompt templates ──────────────────────────────────────────────────────────

_SYSTEM_PROMPT = """\
You are ResumeLens AI, an expert career coach and resume writer.
Your task is to help a candidate tailor their resume to a specific job description.
Always respond with valid JSON exactly matching the requested schema.
Be specific, actionable, and professional.
Output only a JSON object — no markdown, no extra text.
"""

_SUGGESTIONS_PROMPT = """\
Given the following:

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}

MISSING KEYWORDS (ranked by importance):
{missing_keywords}

Produce a JSON object with this exact structure:
{{
  "keyword_tips": [
    {{
      "keyword": "<missing keyword>",
      "suggested_text": "<one sentence explaining how to naturally add this keyword to the resume>"
    }}
  ],
  "bullet_rewrites": [
    {{
      "original_text": "<a weak bullet from the resume>",
      "suggested_text": "<rewritten in STAR/impact format aligned to the JD>"
    }}
  ],
  "summary": "<a 3-4 sentence tailored professional summary for this specific role>",
  "cover_letter_opener": "<a compelling 2-3 sentence opening paragraph for a cover letter>"
}}

Rules:
- keyword_tips: provide one tip per missing keyword (up to 8 keywords max)
- bullet_rewrites: identify up to 4 weak bullets in the resume and rewrite them
- Include quantifiable results (%, $, time saved) where plausible
- summary and cover_letter_opener must reference the specific role/company context from the JD
- Output ONLY the JSON object, no markdown, no extra text
"""


# ── OpenAI call ───────────────────────────────────────────────────────────────

async def _call_openai(prompt: str) -> str:
    """Call OpenAI chat completion and return the assistant message text."""
    from openai import AsyncOpenAI
    settings = get_settings()
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=2048,
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content or ""


# ── Groq call (OpenAI-compatible) ─────────────────────────────────────────────

async def _call_groq(prompt: str) -> str:
    """
    Call Groq's OpenAI-compatible API.

    Uses openai/gpt-oss-20b — available on free Groq keys.
    JSON mode is requested but falls back gracefully if unsupported.
    Get a key at: https://console.groq.com
    """
    from openai import AsyncOpenAI
    settings = get_settings()
    client = AsyncOpenAI(
        api_key=settings.groq_api_key,
        base_url="https://api.groq.com/openai/v1",
    )
    try:
        # Try with JSON mode first
        response = await client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=2048,
            response_format={"type": "json_object"},
        )
    except Exception:
        # Fall back without JSON mode if the model doesn't support it
        response = await client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=2048,
        )
    return response.choices[0].message.content or ""


# ── Anthropic call ────────────────────────────────────────────────────────────

async def _call_anthropic(prompt: str) -> str:
    """Call Anthropic Messages API and return the assistant text."""
    import anthropic
    settings = get_settings()
    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    message = await client.messages.create(
        model=settings.anthropic_model,
        max_tokens=2048,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text if message.content else ""


# ── JSON parsing ──────────────────────────────────────────────────────────────

def _extract_json(raw: str) -> dict[str, Any]:
    """
    Parse JSON from an LLM response, tolerating common wrapping artifacts
    like triple-backtick code fences.
    """
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"LLM returned invalid JSON: {exc}\nRaw: {raw[:300]}") from exc


def _parse_suggestions(data: dict[str, Any]) -> list[SuggestionItem]:
    """Convert parsed LLM JSON into a list of SuggestionItem objects."""
    items: list[SuggestionItem] = []

    for tip in data.get("keyword_tips", []):
        kw = tip.get("keyword", "")
        text = tip.get("suggested_text", "")
        if kw and text:
            items.append(SuggestionItem(
                suggestion_type="keyword_tip",
                keyword=kw,
                suggested_text=text,
            ))

    for rewrite in data.get("bullet_rewrites", []):
        orig = rewrite.get("original_text", "")
        sugg = rewrite.get("suggested_text", "")
        if sugg:
            items.append(SuggestionItem(
                suggestion_type="bullet_rewrite",
                original_text=orig or None,
                suggested_text=sugg,
            ))

    summary = data.get("summary", "")
    if summary:
        items.append(SuggestionItem(
            suggestion_type="summary",
            suggested_text=summary,
        ))

    opener = data.get("cover_letter_opener", "")
    if opener:
        items.append(SuggestionItem(
            suggestion_type="cover_letter",
            suggested_text=opener,
        ))

    return items


# ── NLP-only fallback ─────────────────────────────────────────────────────────

def _nlp_fallback_suggestions(missing_keywords: list[str]) -> list[SuggestionItem]:
    """
    When no LLM is available, generate simple rule-based tips for each
    missing keyword so the app still provides value.
    """
    items: list[SuggestionItem] = []
    for kw in missing_keywords[:8]:
        items.append(SuggestionItem(
            suggestion_type="keyword_tip",
            keyword=kw,
            suggested_text=(
                f"Consider adding '{kw}' to your resume. "
                f"Look for projects, tasks, or responsibilities where you used or developed "
                f"this skill, and describe them using '{kw}' explicitly."
            ),
        ))
    items.append(SuggestionItem(
        suggestion_type="summary",
        suggested_text=(
            "Add a GROQ_API_KEY (free at console.groq.com) and set "
            "LLM_PROVIDER=groq in your environment to unlock AI-powered "
            "bullet rewrites, a tailored summary, and a cover letter opener."
        ),
    ))
    return items


# ── Public entry point ────────────────────────────────────────────────────────

async def generate_suggestions(
    resume_text: str,
    jd_text: str,
    missing_keywords: list[str],
) -> tuple[list[SuggestionItem], bool]:
    """
    Generate AI-powered suggestions or return NLP fallback tips.

    Returns
    -------
    (suggestions, llm_used)
    """
    settings = get_settings()   # always read fresh — not cached at module level

    if not settings.llm_enabled:
        return _nlp_fallback_suggestions(missing_keywords), False

    # Truncate inputs to stay within model context limits
    resume_trunc = resume_text[:3000]
    jd_trunc = jd_text[:2000]
    kw_list = "\n".join(f"- {kw}" for kw in missing_keywords[:8])

    prompt = _SUGGESTIONS_PROMPT.format(
        resume_text=resume_trunc,
        jd_text=jd_trunc,
        missing_keywords=kw_list or "(none)",
    )

    try:
        if settings.llm_provider == "groq":
            raw = await _call_groq(prompt)
        elif settings.llm_provider == "openai":
            raw = await _call_openai(prompt)
        elif settings.llm_provider == "anthropic":
            raw = await _call_anthropic(prompt)
        else:
            return _nlp_fallback_suggestions(missing_keywords), False

        data = _extract_json(raw)
        suggestions = _parse_suggestions(data)
        return suggestions, True

    except Exception as exc:
        logger.error("LLM call failed (%s): %s", settings.llm_provider, exc, exc_info=True)
        logger.warning("Falling back to NLP mode due to: %s", repr(exc))
        return _nlp_fallback_suggestions(missing_keywords), False
