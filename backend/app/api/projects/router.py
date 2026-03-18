"""
Project management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import uuid

from app.db.deps import get_db
from app.db.models.project import Project
from app.db.models.chat_session import ChatSession
from app.db.models.project_memory import ProjectMemory
from .schemas import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectDetailResponse

router = APIRouter(
    prefix="/projects",
    tags=["projects"],
)


@router.post("", response_model=ProjectResponse)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
):
    """Create a new project"""
    project = Project(
        id=f"proj-{uuid.uuid4().hex[:16]}",
        name=payload.name,
        description=payload.description,
        session_count=0,
        memory_count=0,
    )
    
    db.add(project)
    db.commit()
    db.refresh(project)
    
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        session_count=project.session_count,
        memory_count=project.memory_count,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
    )


@router.get("", response_model=List[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db),
):
    """List all projects with updated stats"""
    projects = db.query(Project).order_by(Project.updated_at.desc()).all()
    
    # Update stats for each project
    for project in projects:
        # Count sessions
        session_count = (
            db.query(func.count(ChatSession.id))
            .filter(ChatSession.project_id == project.id)
            .scalar()
        )
        
        # Count memories
        memory_count = (
            db.query(func.count(ProjectMemory.id))
            .filter(ProjectMemory.project_id == project.id)
            .filter(ProjectMemory.approved == True)
            .scalar()
        )
        
        project.session_count = session_count or 0
        project.memory_count = memory_count or 0
    
    db.commit()
    
    return [
        ProjectResponse(
            id=p.id,
            name=p.name,
            description=p.description,
            session_count=p.session_count,
            memory_count=p.memory_count,
            created_at=p.created_at.isoformat(),
            updated_at=p.updated_at.isoformat(),
        )
        for p in projects
    ]


@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
):
    """Get project details with memories and sessions"""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get project memories
    memories = (
        db.query(ProjectMemory)
        .filter(ProjectMemory.project_id == project_id)
        .order_by(ProjectMemory.created_at.desc())
        .all()
    )
    
    # Get project sessions
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.project_id == project_id)
        .order_by(ChatSession.updated_at.desc())
        .limit(20)
        .all()
    )
    
    return ProjectDetailResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        session_count=project.session_count,
        memory_count=project.memory_count,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
        memories=[
            {
                "id": m.id,
                "key": m.key,
                "value": m.value,
                "approved": m.approved,
                "source": m.source,
                "created_at": m.created_at.isoformat(),
            }
            for m in memories
        ],
        sessions=[
            {
                "id": s.id,
                "title": s.title,
                "message_count": s.message_count,
                "created_at": s.created_at.isoformat(),
                "updated_at": s.updated_at.isoformat(),
            }
            for s in sessions
        ],
    )


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: str,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
):
    """Update project name or description"""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if payload.name is not None:
        project.name = payload.name
    
    if payload.description is not None:
        project.description = payload.description
    
    db.commit()
    db.refresh(project)
    
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        session_count=project.session_count,
        memory_count=project.memory_count,
        created_at=project.created_at.isoformat(),
        updated_at=project.updated_at.isoformat(),
    )


@router.delete("/{project_id}")
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
):
    """Delete a project (also deletes associated memories)"""
    project = db.query(Project).filter(Project.id == project_id).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Delete associated memories
    db.query(ProjectMemory).filter(ProjectMemory.project_id == project_id).delete()
    
    # Unlink sessions (don't delete them)
    db.query(ChatSession).filter(ChatSession.project_id == project_id).update(
        {"project_id": None}
    )
    
    # Delete project
    db.delete(project)
    db.commit()
    
    return {"status": "deleted", "id": project_id}
