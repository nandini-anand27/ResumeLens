"""
GET /api/debug/llm  — temporary diagnostic endpoint.
Calls the configured LLM directly and returns the raw result or error.
Remove this router after debugging is complete.
"""
from __future__ import annotations

import traceback

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import get_settings

router = APIRouter(prefix="/api/debug", tags=["debug"])


class LLMDebugResponse(BaseModel):
    provider: str
    model: str
    llm_enabled: bool
    key_prefix: str          # first 8 chars of key so we know it's set
    success: bool
    result: str
    error: str


@router.get("/llm", response_model=LLMDebugResponse)
async def debug_llm() -> LLMDebugResponse:
    """Call the LLM with a minimal prompt and return raw result or full traceback."""
    settings = get_settings()

    key = settings.groq_api_key or settings.openai_api_key or settings.anthropic_api_key
    key_prefix = (key[:8] + "...") if key else "(empty)"

    if not settings.llm_enabled:
        return LLMDebugResponse(
            provider=settings.llm_provider,
            model="",
            llm_enabled=False,
            key_prefix=key_prefix,
            success=False,
            result="",
            error="LLM not enabled — check LLM_PROVIDER and API key env vars",
        )

    try:
        from openai import AsyncOpenAI

        if settings.llm_provider == "groq":
            client = AsyncOpenAI(
                api_key=settings.groq_api_key,
                base_url="https://api.groq.com/openai/v1",
            )
            model = settings.groq_model
        else:
            client = AsyncOpenAI(api_key=settings.openai_api_key)
            model = settings.openai_model

        resp = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": 'Reply with {"ok": true}'}],
            max_tokens=20,
            response_format={"type": "json_object"},
        )
        content = resp.choices[0].message.content or ""
        return LLMDebugResponse(
            provider=settings.llm_provider,
            model=model,
            llm_enabled=True,
            key_prefix=key_prefix,
            success=True,
            result=content,
            error="",
        )

    except Exception as exc:
        return LLMDebugResponse(
            provider=settings.llm_provider,
            model=settings.groq_model if settings.llm_provider == "groq" else settings.openai_model,
            llm_enabled=True,
            key_prefix=key_prefix,
            success=False,
            result="",
            error=traceback.format_exc(),
        )
