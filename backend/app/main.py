from fastapi import FastAPI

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

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

app.include_router(health_router)
app.include_router(memory_router)

@app.get("/")
def root():
    return {"status": "Real-AI backend alive"}
from app.api.memory.write import router as memory_write_router
app.include_router(memory_router)
app.include_router(memory_write_router)

from app.api.prompt_mode.router import router as prompt_mode_router
app.include_router(prompt_mode_router)

from app.api.corrections.router import router as corrections_router
app.include_router(corrections_router)

from app.api.memory_candidates.router import router as memory_candidates_router
app.include_router(memory_candidates_router)

from app.api.llm.router import router as llm_router
app.include_router(llm_router)

from app.api.analysis.router import router as analysis_router
app.include_router(analysis_router)
