# Real-AI

Real-AI is a trust layer for LLM applications. It generates answers, runs multi-probe hallucination checks, scores confidence, stores conversation memory, and exposes analytics APIs for operational visibility.

## What This Application Does

- Runs a FastAPI backend for generation, analysis, memory, sessions, projects, trust metrics, embeddings, and cost analytics.
- Uses PostgreSQL + pgvector for persistent logs, memory embeddings, and analytics data.
- Supports multiple providers (Gemini and Cloudflare Workers AI).
- Provides a React + TypeScript frontend for chat, projects, logs, and user data flows.
- Serves frontend static assets from the backend in production mode.

## Core Capabilities

- Multi-LLM trust analysis with probe pipelines (claim refinement, assumption detection, counterexample generation).
- Confidence scoring with signal aggregation and transparent probe reports.
- Session and project-aware memory workflows.
- Embedding generation and retrieval support.
- Analytics endpoints for trends, model comparison, confidence distribution, and CSV export.
- Cost/token tracking for model usage.

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Pydantic Settings, Gunicorn/Uvicorn
- Database: PostgreSQL 16 + pgvector
- Frontend: React 19, TypeScript, Vite, Tailwind CSS
- Runtime tooling: Docker Compose, Node.js, Python

## Repository Structure

- backend: FastAPI app, models, routers, services, migration and deployment scripts
- frontend: React client app and static server for dist builds
- docs: API and implementation documentation
- tests: integration and pipeline test scripts

## Prerequisites

- Python 3.10+
- Node.js 18+
- Docker (for local PostgreSQL)

## Environment Variables

Create a .env file in backend (or set these in environment):

- GEMINI_API_KEY
- CLOUDFLARE_ACCOUNT_ID
- CLOUDFLARE_API_TOKEN
- DATABASE_URL (default in code: postgresql://postgres:postgres@localhost:5432/real_ai)
- ENVIRONMENT (optional)
- DEBUG (optional)

Do not commit secrets. Keep .env and credential files local.

## Local Development

1. Start PostgreSQL with pgvector:

```bash
cd backend
docker-compose up -d
```

2. Backend setup and run:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

3. Frontend setup and run:

```bash
cd frontend
npm install
npm run dev
```

4. Access:

- API: http://localhost:8000
- OpenAPI docs: http://localhost:8000/docs
- Frontend (dev): http://localhost:5173

## Production Notes

- Backend startup script: backend/startup.sh
- Production server: gunicorn app.main:app with uvicorn workers
- Frontend build output can be served by backend static mounting

## Main API Areas

- /analysis
- /analytics
- /memory and /memory-candidates
- /projects
- /sessions
- /llm
- /embeddings
- /trust-metrics
- /cost
- /user-context

## Testing

Representative test suites are located in:

- backend/tests
- tests

Run specific tests as needed for your environment and configured providers.

## License

Internal project repository. Add a formal license file if you plan public distribution.
