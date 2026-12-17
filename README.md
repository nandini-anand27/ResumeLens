# ResumeLens 🔍

**AI-powered Resume & Job Description Matcher**

Score how well your resume aligns with a job posting, discover keyword gaps, and get
generative AI suggestions — all in a beautiful, responsive dashboard.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite + TypeScript + Tailwind CSS + Framer Motion + Recharts |
| Backend | Python 3.11 + FastAPI + Pydantic v2 |
| Database | SQLite (file) + SQLAlchemy 2.0 async + aiosqlite |
| NLP | spaCy `en_core_web_sm` · scikit-learn TF-IDF · sentence-transformers `all-MiniLM-L6-v2` |
| Text extraction | pdfplumber · PyMuPDF · python-docx |
| GenAI (optional) | OpenAI GPT-4o-mini · Anthropic Claude 3 Haiku |
| Container | Docker + docker-compose |

---

## Quick Start (Docker — one command)

```bash
# 1. Copy and configure environment
cp backend/.env.example backend/.env
# Edit backend/.env — add OPENAI_API_KEY or ANTHROPIC_API_KEY if desired

# 2. Build and run
docker-compose up --build
```

Open **http://localhost** in your browser.

---

## Manual Setup

### Backend

```bash
cd backend

# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download the spaCy language model
python -m spacy download en_core_web_sm

# 4. Configure environment
cp .env.example .env
# Edit .env — set LLM_PROVIDER and API key if desired
# DATABASE_URL defaults to: sqlite+aiosqlite:///./resumelens.db

# 5. Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Start the dev server (proxies /api → localhost:8000)
npm run dev
```

Open **http://localhost:5173**

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## Database

ResumeLens uses SQLite via async SQLAlchemy. The database file is created automatically
at first startup at `backend/resumelens.db`.

**Tables:**
- `analyses` — one row per analysis run (scores, counts, snippets)
- `keywords` — keyword results linked to each analysis
- `suggestions` — GenAI suggestions linked to each analysis

**Migrations (Alembic):**
```bash
cd backend

# Create a new migration after changing models.py
alembic revision --autogenerate -m "describe your change"

# Apply migrations
alembic upgrade head
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/health` | Liveness + DB check |
| `POST` | `/api/extract` | Extract text from PDF/DOCX/TXT upload |
| `POST` | `/api/analyze` | Full NLP analysis → score + keywords |
| `POST` | `/api/suggest` | GenAI suggestions (NLP fallback if no key) |
| `GET`  | `/api/history` | Paginated history list |
| `GET`  | `/api/history/{id}` | Full detail for one analysis |
| `DELETE` | `/api/history/{id}` | Delete an analysis |

---

## Scoring Algorithm

```
final_score = w_keyword  × tfidf_cosine_similarity   (default 40%)
            + w_semantic × semantic_cosine_similarity (default 40%)
            + w_skills   × skills_coverage            (default 20%)
```

Weights are configurable via `.env`:
```
WEIGHT_KEYWORD=0.40
WEIGHT_SEMANTIC=0.40
WEIGHT_SKILLS=0.20
```

---

## Configuration (.env)

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `none` | `openai` \| `anthropic` \| `none` |
| `OPENAI_API_KEY` | — | OpenAI key for GPT-4o-mini |
| `ANTHROPIC_API_KEY` | — | Anthropic key for Claude Haiku |
| `DATABASE_URL` | `sqlite+aiosqlite:///./resumelens.db` | SQLAlchemy async URL |
| `WEIGHT_KEYWORD` | `0.40` | TF-IDF weight in final score |
| `WEIGHT_SEMANTIC` | `0.40` | Semantic weight in final score |
| `WEIGHT_SKILLS` | `0.20` | Skills coverage weight |
| `MAX_FILE_SIZE_MB` | `5` | Upload size limit |
| `ALLOWED_ORIGINS` | `http://localhost:5173,...` | CORS allowed origins |

---

## Project Structure

```
resume lens/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app, middleware, routers
│   │   ├── config.py         # Pydantic settings
│   │   ├── database.py       # Async SQLAlchemy engine + session
│   │   ├── models.py         # ORM models (Analysis, Keyword, Suggestion)
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   ├── routers/
│   │   │   ├── extract.py    # POST /api/extract
│   │   │   ├── analyze.py    # POST /api/analyze
│   │   │   ├── suggest.py    # POST /api/suggest
│   │   │   ├── history.py    # GET/DELETE /api/history
│   │   │   └── health.py     # GET /api/health
│   │   ├── services/
│   │   │   ├── matcher.py    # TF-IDF + semantic + skills scoring
│   │   │   └── llm_service.py# OpenAI / Anthropic / NLP fallback
│   │   └── utils/
│   │       ├── text_cleaner.py  # spaCy preprocessing
│   │       ├── file_extractor.py# PDF/DOCX/TXT extraction
│   │       └── skills_dict.py   # Curated skills vocabulary
│   ├── tests/
│   │   ├── test_matcher.py   # Unit tests for scoring + NLP
│   │   └── test_api.py       # Integration tests for endpoints
│   ├── alembic/              # Migration scripts
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/       # Navbar, Footer
│   │   │   ├── ui/           # ScoreGauge, RadarChart, FileDropzone, …
│   │   │   ├── analysis/     # ResultsDashboard, KeywordChips, SuggestionsPanel
│   │   │   └── landing/      # Hero, HowItWorks, Features, FAQ
│   │   ├── pages/            # LandingPage, AnalyzePage, HistoryPage, DetailPage
│   │   ├── hooks/            # useAnalysis, useTheme
│   │   ├── store/            # Zustand app store
│   │   ├── utils/            # api.ts, helpers.ts, sampleData.ts
│   │   └── types/            # Shared TypeScript interfaces
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
└── docker-compose.yml
```

---

## Privacy

Resumes are processed in memory and **never written to disk as files**. The SQLite
database stores only a 500-character preview snippet alongside your scores, so the
History page is useful without retaining full document content.

---

## Possible Future Improvements

1. **User authentication** — JWT-based accounts so multiple users can maintain private histories.
2. **Resume section parser** — dedicated ML model to segment resume into Experience / Skills / Education sections for more precise scoring.
3. **Batch analysis** — compare one resume against multiple JDs simultaneously and rank the best fit.
4. **Resume editor** — in-browser rich-text editor with real-time keyword highlighting as you type.
5. **PostgreSQL support** — swap the `DATABASE_URL` to Postgres for multi-instance deployments; SQLAlchemy async handles both.
6. **Streaming AI suggestions** — stream LLM output token-by-token to the frontend via Server-Sent Events.
7. **Export to DOCX** — generate a reformatted resume with AI-suggested improvements already applied.
8. **Job board integration** — browser extension or scraper to pull JD text directly from LinkedIn/Indeed.
9. **Skill trend analytics** — aggregate missing keywords across all history entries to show which skills to learn next.
10. **Multilingual support** — swap spaCy model and embedding model for non-English resumes.
