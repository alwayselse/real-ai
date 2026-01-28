from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.db.models.user_memory import UserMemory
from app.db.models.project_memory import ProjectMemory
from app.db.models.session_memory import SessionMemory

router = APIRouter(prefix="/memory", tags=["memory"])

@router.get("/user")
def list_user_memory(db: Session = Depends(get_db)):
    return db.query(UserMemory).all()

@router.get("/project/{project_id}")
def list_project_memory(project_id: str, db: Session = Depends(get_db)):
    return (
        db.query(ProjectMemory)
        .filter(ProjectMemory.project_id == project_id)
        .all()
    )

@router.get("/session/{session_id}")
def list_session_memory(session_id: str, db: Session = Depends(get_db)):
    return (
        db.query(SessionMemory)
        .filter(SessionMemory.session_id == session_id)
        .all()
    )
