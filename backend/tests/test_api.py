"""
Integration tests for the FastAPI endpoints.
Uses an in-memory SQLite database so no files are created.
"""
from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db_dep
from app.main import app

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, future=True)
TestSessionLocal = async_sessionmaker(
    bind=test_engine, class_=AsyncSession, expire_on_commit=False
)


async def override_get_db():
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@pytest_asyncio.fixture(autouse=True)
async def setup_test_db():
    """Create all tables in the in-memory test database before each test."""
    async with test_engine.begin() as conn:
        from app import models  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)
    app.dependency_overrides[get_db_dep] = override_get_db
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


RESUME = """
Senior Python Engineer with 6 years of experience building scalable web applications.
Proficient in Python, FastAPI, Django, Docker, Kubernetes, and PostgreSQL.
Built CI/CD pipelines with GitHub Actions. Strong knowledge of AWS and microservices.
B.Sc. Computer Science.
"""

JD = """
We need a Senior Python Engineer with 5+ years experience.
Must know Python, FastAPI, Docker, PostgreSQL, and AWS.
Experience with Kubernetes and CI/CD is a plus.
Bachelor's degree required.
"""


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["db"] == "ok"


@pytest.mark.asyncio
async def test_analyze_returns_score(client):
    response = await client.post(
        "/api/analyze",
        json={"resume_text": RESUME, "jd_text": JD},
    )
    assert response.status_code == 200
    data = response.json()
    assert "overall_score" in data
    assert 0 <= data["overall_score"] <= 100
    assert "analysis_id" in data
    assert data["matched_count"] + data["missing_count"] + data["partial_count"] == len(data["keywords"])


@pytest.mark.asyncio
async def test_analyze_persists_to_history(client):
    # Run analysis
    r1 = await client.post("/api/analyze", json={"resume_text": RESUME, "jd_text": JD})
    assert r1.status_code == 200
    aid = r1.json()["analysis_id"]

    # Check history
    r2 = await client.get("/api/history")
    assert r2.status_code == 200
    items = r2.json()["items"]
    assert any(item["analysis_id"] == aid for item in items)


@pytest.mark.asyncio
async def test_get_analysis_by_id(client):
    r1 = await client.post("/api/analyze", json={"resume_text": RESUME, "jd_text": JD})
    aid = r1.json()["analysis_id"]

    r2 = await client.get(f"/api/history/{aid}")
    assert r2.status_code == 200
    assert r2.json()["analysis_id"] == aid


@pytest.mark.asyncio
async def test_delete_analysis(client):
    r1 = await client.post("/api/analyze", json={"resume_text": RESUME, "jd_text": JD})
    aid = r1.json()["analysis_id"]

    r_del = await client.delete(f"/api/history/{aid}")
    assert r_del.status_code == 204

    r_get = await client.get(f"/api/history/{aid}")
    assert r_get.status_code == 404


@pytest.mark.asyncio
async def test_suggest_nlp_fallback(client):
    """Suggest endpoint should work in NLP-only mode (no LLM key)."""
    response = await client.post(
        "/api/suggest",
        json={
            "resume_text": RESUME,
            "jd_text": JD,
            "missing_keywords": ["kafka", "terraform"],
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "suggestions" in data
    assert len(data["suggestions"]) > 0
    assert data["llm_used"] is False


@pytest.mark.asyncio
async def test_analyze_short_text_rejected(client):
    """Texts shorter than 50 chars should be rejected with 422."""
    response = await client.post(
        "/api/analyze",
        json={"resume_text": "too short", "jd_text": "also short"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_history_pagination(client):
    # Create 3 analyses
    for _ in range(3):
        await client.post("/api/analyze", json={"resume_text": RESUME, "jd_text": JD})

    r = await client.get("/api/history?limit=2&skip=0")
    assert r.status_code == 200
    assert len(r.json()["items"]) == 2
    assert r.json()["total"] == 3
