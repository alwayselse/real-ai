import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.api.memory.schemas import MemoryCreate, MemoryUpdate, MemoryResponse
from app.db.models.user_memory import UserMemory
from app.db.models.project_memory import ProjectMemory

router = APIRouter(prefix="/memory", tags=["memory"])


@router.post("/user")
def create_user_memory(
    payload: MemoryCreate,
    db: Session = Depends(get_db),
):
    memory = UserMemory(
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


@router.patch("/project/{memory_id}", response_model=MemoryResponse)
def update_project_memory(
    memory_id: int,
    payload: MemoryUpdate,
    db: Session = Depends(get_db),
):
    """Update project memory (edit key, value, or approval status)"""
    memory = db.get(ProjectMemory, memory_id)
    
    if not memory:
        raise HTTPException(status_code=404, detail="Project memory not found")
    
    if payload.key is not None:
        memory.key = payload.key
    
    if payload.value is not None:
        memory.value = payload.value
    
    if payload.approved is not None:
        memory.approved = payload.approved
    
    db.commit()
    db.refresh(memory)
    
    return MemoryResponse(
        id=memory.id,
        project_id=memory.project_id,
        key=memory.key,
        value=memory.value,
        approved=memory.approved,
        source=memory.source,
        created_at=memory.created_at.isoformat(),
    )
