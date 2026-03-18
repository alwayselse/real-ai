from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.api.health import router as health_router
from app.api.memory.read import router as memory_router
from app.db.session import engine
from app.db.base import Base

# 👇 IMPORTANT: import models so tables are registered
import app.db.models  # noqa

app = FastAPI(
    title="Real-AI",
    version="0.1.0",
    description="Trust layer for LLMs"
)

# CORS middleware - allow frontend to make requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

# Include all API routers
app.include_router(health_router)
app.include_router(memory_router)

@app.get("/api")
def api_root():
    return {"status": "Real-AI API alive"}
from app.api.memory.write import router as memory_write_router
app.include_router(memory_router)
app.include_router(memory_write_router)

from app.api.prompt_mode.router import router as prompt_mode_router
app.include_router(prompt_mode_router)

from app.api.corrections.router import router as corrections_router
app.include_router(corrections_router)

from app.api.projects.router import router as projects_router
app.include_router(projects_router)

from app.api.memory_candidates.router import router as memory_candidates_router
app.include_router(memory_candidates_router)

from app.api.llm.router import router as llm_router
app.include_router(llm_router)

from app.api.analysis.router import router as analysis_router
app.include_router(analysis_router)

from app.api.analytics.router import router as analytics_router
app.include_router(analytics_router)

from app.api.embeddings import router as embeddings_router
app.include_router(embeddings_router)

from app.api.trust_metrics import router as trust_router
app.include_router(trust_router)

from app.api.cost_analytics import router as cost_router
app.include_router(cost_router)

from app.api.quick_chat import router as quick_chat_router
app.include_router(quick_chat_router)

from app.api.user_context import router as user_context_router
app.include_router(user_context_router)

from app.api.sessions import router as sessions_router
app.include_router(sessions_router)

# Serve static files from frontend build
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/assets", StaticFiles(directory=str(static_dir / "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        # If it's an API route, let it pass through
        if full_path.startswith(("api/", "health", "memory", "analysis", "analytics", "llm", "cost", "trust", "embeddings", "quick-chat", "user-context", "sessions")):
            return {"error": "Not found"}
        
        # Serve index.html for all other routes (SPA routing)
        index_file = static_dir / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        return {"error": "Frontend not found"}
