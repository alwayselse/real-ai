# Real-AI

> Trust layer for LLM applications: generation, hallucination analysis, confidence scoring, memory, and analytics in one system.

Real-AI is a full-stack platform built around **trust-aware LLM usage**. It combines a FastAPI backend, PostgreSQL + pgvector storage, Cloudflare Workers AI models, and a React frontend to let teams run conversations, inspect model behavior, track cost/confidence trends, and manage memory context with human review loops.

![Backend](https://img.shields.io/badge/Backend-FastAPI-009688)
![Frontend](https://img.shields.io/badge/Frontend-React%2019-61DAFB)
![Database](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20pgvector-336791)
![AI](https://img.shields.io/badge/AI-Cloudflare%20Workers%20AI-F38020)
![API](https://img.shields.io/badge/API-REST-blue)
![License](https://img.shields.io/badge/License-Unlicensed-lightgrey)

---

## 1) Hero Section

### Value proposition
Real-AI helps you **ship LLM features with observability and trust controls**, not just raw generation.

### What it is
A production-style LLM orchestration stack with:
- primary model generation
- probe-based hallucination analysis
- AI-assisted confidence scoring
- session/project/user memory
- analytics + cost intelligence
- temporary private chat mode (no logging)

---

## 2) Overview

Real-AI is for teams building AI products that need **auditability, explainability, and operational visibility**.

It solves the gap between “LLM response returned” and “can we trust/measure this system in production?” by storing interaction traces, extracting quality signals, and exposing dashboards + APIs for evaluation.

Primary users:
- AI product engineers
- applied ML / trust & safety engineers
- internal platform teams
- researchers monitoring LLM behavior

---

## 3) Features

### Core platform
- Chat generation with model selection (`/analysis/generate-with-probes`, `/llm/generate`)
- Request-level IDs and persisted conversation logs
- Session lifecycle management (create/list/load/archive/delete)
- Project grouping for memory and chat history

### Backend
- FastAPI modular routers (`analysis`, `analytics`, `trust`, `cost`, `memory`, `projects`, `sessions`, etc.)
- SQLAlchemy models for logs, probes, trust events, memory entities
- Prompt assembly with approved memory + trust nudges
- Cost estimation pipeline using model pricing config

### Frontend
- React + TypeScript single-page app
- Chat UI with model picker and confidence/hallucination surfacing
- Logs table with sorting, pagination, CSV export
- Analytics modal for overview/trends/model comparison
- Project and memory management screens

### AI/ML capabilities
- Cloudflare Workers AI model execution
- Parallel multi-probe analysis:
  - claim refinement
  - assumption detection
  - counterexample generation
- AI-based confidence scoring with 3 evaluator prompts
- Embedding generation + semantic retrieval using pgvector

### Infra & ops
- Dockerized backend
- Local PostgreSQL 16 + pgvector via Docker Compose
- Gunicorn + Uvicorn worker runtime
- Frontend static serving by backend in production build mode

### Analytics/admin
- Conversation analytics, distributions, heatmaps, trends
- Trust metrics by model/domain/time window
- Cost summary, trend, and linear forecast endpoints
- User context dashboard and memory impact metrics

### Integrations
- Cloudflare Workers AI (generation + embeddings)
- Optional Gemini provider code exists but is not registered in runtime registry

### Developer experience
- OpenAPI docs (`/docs`)
- Structured service layer and explicit router modules
- Test suites under `backend/tests` and `tests/`

---

## 4) Architecture

### High-level
```mermaid
flowchart LR
    UI[React Frontend] --> API[FastAPI API Layer]
    API --> GEN[LLM Provider Registry]
    GEN --> CF[Cloudflare Workers AI]
    API --> PIPE[Hallucination & Confidence Pipeline]
    API --> MEM[Memory Services]
    MEM --> VEC[(PostgreSQL + pgvector)]
    PIPE --> DB[(PostgreSQL)]
    API --> DB
```

### Request/data flow (`/analysis/generate-with-probes`)
```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant BE as FastAPI
    participant LLM as Cloudflare Model
    participant P as Probe Orchestrator
    participant C as Confidence Evaluators
    participant DB as PostgreSQL

    U->>FE: Send prompt
    FE->>BE: POST /analysis/generate-with-probes
    BE->>LLM: Generate master answer
    BE->>BE: Baseline checks (claims/overconfidence/memory grounding)
    BE->>P: Run 3 probes in parallel
    P-->>BE: Probe reports + signals
    BE->>C: 3 AI evaluator scoring calls
    C-->>BE: Confidence evaluations
    BE->>DB: Save conversation/probe/cost/session updates
    BE-->>FE: Answer + analysis payload
```

### Component relationships
- **API routers** orchestrate use-cases.
- **Service layer** handles LLM/provider calls, prompt assembly, probe execution, embeddings, and session logic.
- **Data layer** persists logs/events/memory and supports vector similarity search.

### AI system specifics
- **RAG-like behavior**: session context retrieval via embeddings (`/embeddings/search`, `SessionChatEmbeddings.search_relevant_turns`).
- **Memory system**: approved user/project memory + session memory merged by precedence (`project > user > session`).
- **Embeddings**: Cloudflare BGE model (`@cf/baai/bge-base-en-v1.5`, 768-d vectors).
- **Vector DB usage**: pgvector cosine distance in SQL query (`embedding <=> :query_vec::vector`).
- **Agent-style orchestration**: parallel probes + parallel evaluator scoring via `asyncio.gather`.
- **Streaming pipelines**: not implemented; request/response mode only.

---

## 5) Tech Stack

| Category | Stack |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Axios, React Router |
| Backend | FastAPI, Uvicorn, Gunicorn, SQLAlchemy, Pydantic, aiohttp |
| Database | PostgreSQL 16, pgvector |
| AI/ML | Cloudflare Workers AI (LLMs + embeddings), multi-model probe pipeline |
| Infrastructure | Docker, Docker Compose |
| DevOps | Startup migration script + Gunicorn runtime |
| Authentication | Not implemented (currently open API + permissive CORS) |
| Deployment | Docker image, Azure-oriented scripts/config, static asset serving via backend |
| APIs/Integrations | REST APIs, Cloudflare AI endpoints |

---

## 6) Core Workflows

### A) Chat + trust analysis flow
1. Frontend sends prompt to `/analysis/generate-with-probes`.
2. Backend generates answer with selected model.
3. Baseline deterministic checks run (claims, overconfidence, memory grounding, contradictions/overclaims).
4. Probe orchestrator runs 3 probe models in parallel.
5. AI confidence explainers run 3 evaluator prompts in parallel.
6. Conversation + probe logs + token/cost metadata are stored.
7. Session metadata (count/title) updates automatically.

### B) Temporary chat flow (private mode)
1. Frontend toggles Temporary Chat.
2. Requests go to `/quick-chat/send`.
3. Backend performs direct model call with no logging/analytics/memory/probes.

### C) Session memory retrieval flow
1. New prompt includes `session_id`.
2. Backend embeds query and runs pgvector similarity search for relevant prior turns.
3. Relevant context count is attached to analysis output.
4. New turn embedding is stored for future retrieval.

### D) Human learning loop
1. User submits correction (`/corrections`).
2. Claim diff + candidate extraction runs.
3. Memory candidate is created.
4. Reviewer approves/rejects candidate (`/memory-candidates/{id}/review`).
5. Approved candidate is materialized as project memory.

### E) Analytics/cost/trust flow
1. Conversation logs persist confidence, signals, tokens, and estimated cost.
2. Analytics endpoints aggregate trends/distributions/model comparison.
3. Trust metrics endpoints group confidence/signals by model/domain/window.
4. Cost endpoints provide summaries, trends, and forecast projections.

---

## 7) Project Structure

```text
real-ai/
├── backend/
│   ├── app/
│   │   ├── api/                 # FastAPI routers (analysis, analytics, trust, cost, memory, etc.)
│   │   ├── services/            # LLM providers, probes, embeddings, prompt/memory/session logic
│   │   ├── db/
│   │   │   ├── models/          # SQLAlchemy models
│   │   │   └── session.py       # Engine/session factory
│   │   ├── core/                # Settings, pricing
│   │   └── main.py              # App assembly + router registration + static mounting
│   ├── Dockerfile
│   ├── docker-compose.yml       # Local Postgres + pgvector
│   ├── startup.sh               # Runtime startup + lightweight migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/               # Chat, logs, projects, user data
│   │   ├── components/          # Sidebar, analytics/report modals, warnings
│   │   ├── contexts/            # Session + temporary mode state
│   │   ├── api/                 # Fetch clients for sessions/projects
│   │   └── services/api.ts      # Axios API client modules
│   └── package.json
├── docs/                        # Deep technical docs and implementation notes
├── tests/                       # Integration and scenario tests
└── README.md
```

---

## 8) API Documentation

### API style
- REST endpoints
- JSON payloads
- No auth token required in current implementation

### Main endpoint groups

| Group | Prefix | Purpose |
|---|---|---|
| Health | `/health` | Service status |
| Generation/Trust | `/analysis`, `/llm`, `/quick-chat` | Core LLM operations |
| Memory | `/memory`, `/memory-candidates`, `/user-context` | Memory CRUD + review workflows |
| Organization | `/projects`, `/sessions`, `/prompt-mode` | Project/session/prompt behavior |
| Analytics | `/analytics`, `/trust`, `/cost` | Logs, trust metrics, usage cost |
| Embeddings | `/embeddings` | Vector store and semantic retrieval |

### Example request
```bash
curl -X POST http://localhost:8000/analysis/generate-with-probes \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain retrieval-augmented generation",
    "model_id": "@cf/openai/gpt-oss-120b",
    "run_probes": true,
    "session_id": "session-123",
    "domain": "tech"
  }'
```

### Example response (shape)
```json
{
  "answer": "...",
  "model": "@cf/openai/gpt-oss-120b",
  "execution_time_ms": 2300,
  "analysis": {
    "confidence_score": 0.74,
    "total_signals": 3,
    "signals_by_type": {
      "ambiguous_claim": 1,
      "assumption": 1,
      "counterexample": 1
    },
    "probe_summaries": []
  },
  "request_id": "req-...",
  "success": true
}
```

---

## 9) AI/ML Section

### Models in active provider registry
- `@cf/openai/gpt-oss-120b`
- `@cf/meta/llama-3.3-70b-instruct-fp8-fast`
- `@cf/qwen/qwen3-30b-a3b-fp8`
- `@cf/mistralai/mistral-small-3.1-24b-instruct`
- `@cf/meta/llama-4-scout-17b-16e-instruct`

### Orchestration pattern
- Primary generation call
- Baseline deterministic signal extraction
- Parallel probe execution
- Parallel evaluator scoring
- Unified confidence output + persisted trace

### Embeddings/retrieval
- Embedding model: `@cf/baai/bge-base-en-v1.5`
- Dimension: 768
- Store: `memory_embedding` table with vector column
- Retrieval: cosine distance SQL over pgvector

### Memory system
- User/project/session memory entities
- Approved-only policy for persistent memory usage
- Human approval gate on candidate promotion

### Evaluation logic
- Confidence is AI-evaluator averaged (0–100 scaled to 0.0–1.0)
- Includes evaluator-specific reasoning text

### Training/fine-tuning
- No in-repo model training pipeline
- Inference-time orchestration only

---

## 10) Security Considerations

Current state from code:
- **Authentication/Authorization:** not implemented
- **CORS:** `allow_origins=["*"]` (open)
- **Secrets:** loaded from environment variables (`.env` support)
- **Data isolation:** project/session IDs partition data, but no user auth boundary
- **Production hardening needed:**
  - auth + RBAC
  - stricter CORS
  - rate limiting
  - request validation hardening + abuse controls

---

## 11) Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker

### Clone
```bash
git clone https://github.com/alwayselse/real-ai.git
cd real-ai
```

### Database (local)
```bash
cd backend
docker-compose up -d
```

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Optional Docker backend runtime
```bash
cd backend
docker build -t real-ai-backend .
docker run --rm -p 8000:8000 --env-file .env real-ai-backend
```

### Migrations
This repo uses script-driven/SQL migration steps (not full Alembic workflow):
- `backend/startup.sh`
- `backend/migrate_session_memory.py`
- `backend/migrate_projects.py`
- other `migrate_*.py` scripts

---

## 12) Environment Variables

### Backend (`backend/.env`)

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | Yes | PostgreSQL/SQLite connection string |
| `CLOUDFLARE_ACCOUNT_ID` | Yes (for LLM/embeddings) | Cloudflare account identifier |
| `CLOUDFLARE_API_TOKEN` | Yes (for LLM/embeddings) | Cloudflare API token |
| `GEMINI_API_KEY` | Optional/legacy | Gemini provider key (provider code exists, not registered by default) |
| `ENVIRONMENT` | Optional | Runtime environment label |
| `DEBUG` | Optional | Debug mode flag |
| `DB_POOL_SIZE` | Optional | SQLAlchemy pool size |
| `DB_MAX_OVERFLOW` | Optional | SQLAlchemy max overflow |
| `DB_POOL_TIMEOUT` | Optional | SQLAlchemy pool timeout |
| `DB_ECHO` | Optional | SQL query logging |

### Frontend (`frontend/.env`)

| Variable | Required | Description |
|---|---|---|
| `VITE_API_BASE_URL` | Optional | Base URL for axios client (`frontend/src/services/api.ts`) |
| `VITE_API_URL` | Optional | Base URL for sessions API client (`frontend/src/api/sessions.ts`) |

---

## 13) Deployment

### Current deployment shape
- Backend containerized with Python 3.11 slim image
- Gunicorn + Uvicorn workers via `startup.sh`
- Optional static frontend bundle served from `backend/static`
- Azure-oriented docs/scripts are present in repository

### Typical production topology
1. Reverse proxy/load balancer in front of FastAPI service
2. Managed PostgreSQL with pgvector extension
3. Backend containers scaled horizontally
4. Cloudflare Workers AI used as external model runtime

### CI/CD
- No GitHub Actions workflow files in repository currently
- Deploy scripts and compose configs are present

---

## 14) Performance & Scalability

Implemented:
- DB connection pooling (non-SQLite)
- Parallel probe execution (`asyncio.gather`)
- Parallel confidence evaluator execution
- Vector similarity retrieval with pgvector
- Session-aware context narrowing (`top_k`, similarity thresholds)

Not yet implemented:
- Dedicated queue/worker system (Celery/RQ/etc.)
- Streaming responses
- Multi-tenant isolation controls
- Cache layer (Redis) for hot paths

---

## 15) Known Limitations

- No authentication/authorization layer
- CORS is globally open
- Migration strategy is script-based and partially ad hoc
- Some frontend/back-end interfaces show drift (legacy fields/defaults in types)
- No built-in CI workflow definitions in repo
- No explicit open-source license file currently

---

## 16) Future Improvements

- Add auth (JWT/OAuth) + role-based access
- Introduce formal migration management (Alembic-first workflow)
- Add Redis cache and background worker queue
- Add streaming token responses for chat UX
- Improve schema/version contracts between frontend and backend
- Add evaluation datasets and regression benchmarks for trust scoring
- Add CI pipelines (lint/test/build/security scans)

---

## 17) Contributing

1. Fork the repo and create a feature branch.
2. Keep changes scoped and documented.
3. Run local checks before PR:
   - frontend lint/build
   - backend tests (as applicable)
4. Include API/schema updates if behavior changes.
5. Open a PR with:
   - summary of change
   - testing notes
   - migration notes (if any)

For larger architecture changes, include rationale and rollout plan in PR description.

---

## 18) License

No license file is currently present in this repository. If you plan to open-source usage formally, add a `LICENSE` file (for example MIT/Apache-2.0) and update this section.

---

## 19) Author / Credits

- **Primary repository author:** Nikhil Jha ([alwayselse](https://github.com/alwayselse))
- Built with FastAPI, React, PostgreSQL/pgvector, and Cloudflare Workers AI.

---

## Quick Start URLs

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- Frontend dev: `http://localhost:5173`
