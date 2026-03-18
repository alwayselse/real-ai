"""
Embeddings API - Store and search conversation embeddings.
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.db.deps import get_db
from app.core.config import settings
from app.services.embeddings import CloudflareEmbeddingGenerator, SessionChatEmbeddings


router = APIRouter(
    prefix="/embeddings",
    tags=["embeddings"],
)


# ============================================================================
# Schemas
# ============================================================================

class StoreConversationRequest(BaseModel):
    """Request to store a conversation turn with embedding."""
    session_id: str = Field(..., example="sess-abc123")
    user_query: str = Field(..., example="What is machine learning?")
    ai_response: str = Field(..., example="Machine learning is...")
    conversation_id: Optional[str] = Field(None, example="req-xyz789")


class SearchRequest(BaseModel):
    """Request to search for relevant conversations."""
    session_id: str = Field(..., example="sess-abc123")
    query: str = Field(..., example="Tell me about ML")
    top_k: int = Field(default=3, ge=1, le=10)
    similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class RelevantTurn(BaseModel):
    """A relevant conversation turn."""
    id: int
    turn_number: int
    content: str
    conversation_id: Optional[str]
    similarity: float
    distance: float


class SearchResponse(BaseModel):
    """Search results."""
    session_id: str
    query: str
    total_results: int
    relevant_turns: List[RelevantTurn]


class SessionStatsResponse(BaseModel):
    """Session embedding statistics."""
    session_id: str
    total_turns: int
    next_turn_number: int


# ============================================================================
# Helper Functions
# ============================================================================

def get_embedding_generator() -> CloudflareEmbeddingGenerator:
    """Create Cloudflare embedding generator from config."""
    account_id = settings.CLOUDFLARE_ACCOUNT_ID
    api_token = settings.CLOUDFLARE_API_TOKEN
    
    if not account_id or not api_token:
        raise HTTPException(
            status_code=500,
            detail="Cloudflare credentials not configured"
        )
    
    return CloudflareEmbeddingGenerator(
        account_id=account_id,
        api_token=api_token
    )


# ============================================================================
# API Endpoints
# ============================================================================

@router.post("/store-conversation", status_code=201)
async def store_conversation(
    request: StoreConversationRequest,
    db: Session = Depends(get_db)
):
    """
    Store a conversation turn with vector embedding.
    
    This endpoint:
    1. Combines user query + AI response
    2. Generates embedding using Cloudflare Workers AI
    3. Stores in memory_embedding table
    
    Use this to gradually build up session context.
    """
    try:
        # Create embedding generator
        embedding_gen = get_embedding_generator()
        session_embeddings = SessionChatEmbeddings(db, embedding_gen)
        
        # Get next turn number
        turn_number = session_embeddings.get_next_turn_number(request.session_id)
        
        # Store conversation with embedding
        mem_embed = await session_embeddings.store_conversation_turn(
            session_id=request.session_id,
            turn_number=turn_number,
            user_query=request.user_query,
            ai_response=request.ai_response,
            conversation_id=request.conversation_id
        )
        
        return {
            "success": True,
            "message": "Conversation turn stored with embedding",
            "embedding_id": mem_embed.id,
            "session_id": mem_embed.session_id,
            "turn_number": mem_embed.turn_number,
            "embedding_model": mem_embed.embedding_model,
            "embedding_dimension": len(mem_embed.embedding) if mem_embed.embedding else 0
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to store conversation: {str(e)}"
        )


@router.post("/search", response_model=SearchResponse)
async def search_relevant_conversations(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search for relevant past conversations using semantic similarity.
    
    This endpoint:
    1. Embeds the search query
    2. Uses pgvector cosine similarity to find relevant turns
    3. Returns top-k most similar conversations above threshold
    
    **Use case:** Find relevant context for follow-up questions.
    """
    try:
        # Create embedding generator
        embedding_gen = get_embedding_generator()
        session_embeddings = SessionChatEmbeddings(db, embedding_gen)
        
        # Search for relevant turns
        relevant_turns = await session_embeddings.search_relevant_turns(
            session_id=request.session_id,
            query=request.query,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold
        )
        
        return SearchResponse(
            session_id=request.session_id,
            query=request.query,
            total_results=len(relevant_turns),
            relevant_turns=[
                RelevantTurn(**turn) for turn in relevant_turns
            ]
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/session/{session_id}/stats", response_model=SessionStatsResponse)
def get_session_stats(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get embedding statistics for a session.
    
    Returns:
    - Total conversation turns stored
    - Next turn number
    """
    try:
        embedding_gen = get_embedding_generator()
        session_embeddings = SessionChatEmbeddings(db, embedding_gen)
        
        total_turns = session_embeddings.get_session_turn_count(session_id)
        next_turn = session_embeddings.get_next_turn_number(session_id)
        
        return SessionStatsResponse(
            session_id=session_id,
            total_turns=total_turns,
            next_turn_number=next_turn
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get session stats: {str(e)}"
        )
