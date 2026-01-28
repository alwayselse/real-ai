import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.api.memory.schemas import MemoryCreate
from app.db.models.user_memory import UserMemory
from app.db.models.project_memory import ProjectMemory

router = APIRouter(prefix="/memory", tags=["memory"])


@router.post("/user")
def create_user_memory(
    payload: MemoryCreate,
    db: Session = Depends(get_db),
):
    memory = UserMemory(
        id=str(uuid.uuid4()),
        key=payload.key,
        value=payload.value,
        approved=False,
        source="user",
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory

@router.post("/project/{project_id}")
def create_project_memory(
    project_id: str,
    payload: MemoryCreate,
    db: Session = Depends(get_db),
):
    memory = ProjectMemory(
        id=str(uuid.uuid4()),
        project_id=project_id,
        key=payload.key,
        value=payload.value,
        approved=False,
        source="user",
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory

@router.post("/user/{memory_id}/approve")
def approve_user_memory(
    memory_id: str,
    db: Session = Depends(get_db),
):
    memory = db.get(UserMemory, memory_id)

    if not memory:
        return {"error": "User memory not found"}

    memory.approved = True
    db.commit()

    return memory

@router.delete("/user/{memory_id}")
def delete_user_memory(
    memory_id: str,
    db: Session = Depends(get_db),
):
    memory = db.get(UserMemory, memory_id)

    if not memory:
        return {"error": "User memory not found"}

    db.delete(memory)
    db.commit()

    return {"status": "deleted"}

@router.post("/project/{memory_id}/approve")
def approve_project_memory(
    memory_id: str,
    db: Session = Depends(get_db),
):
    memory = db.get(ProjectMemory, memory_id)

    if not memory:
        return {"error": "Project memory not found"}

    memory.approved = True
    db.commit()

    return memory

@router.delete("/project/{memory_id}")
def delete_project_memory(
    memory_id: str,
    db: Session = Depends(get_db),
):
    memory = db.get(ProjectMemory, memory_id)

    if not memory:
        return {"error": "Project memory not found"}

    db.delete(memory)
    db.commit()

    return {"status": "deleted"}
