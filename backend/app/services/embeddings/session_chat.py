"""
Session chat embeddings service for semantic search over conversation history.
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.models.memory_embedding import MemoryEmbedding
from .generator import CloudflareEmbeddingGenerator


class SessionChatEmbeddings:
    """Manage embeddings for session chat conversations."""
    
    def __init__(self, db: Session, embedding_gen: CloudflareEmbeddingGenerator):
        """
        Initialize session chat embeddings service.
        
        Args:
            db: Database session
            embedding_gen: Cloudflare embedding generator
        """
        self.db = db
        self.embedding_gen = embedding_gen
    
    async def store_conversation_turn(
        self,
        session_id: str,
        turn_number: int,
        user_query: str,
        ai_response: str,
        conversation_id: Optional[str] = None
    ) -> MemoryEmbedding:
        """
        Embed and store a conversation turn.
        
        Args:
            session_id: Session ID
            turn_number: Turn number in conversation
            user_query: User's query
            ai_response: AI's response
            conversation_id: Optional conversation log ID
            
        Returns:
            Created MemoryEmbedding record
        """
        # Combine query + response for richer context
        combined_text = f"User: {user_query}\nAssistant: {ai_response}"
        
        # Generate embedding
        embedding = await self.embedding_gen.embed_text(combined_text)
        
        # Store in database
        mem_embed = MemoryEmbedding(
            session_id=session_id,
            turn_number=turn_number,
            conversation_id=conversation_id,
            memory_type="session_chat",
            content_text=combined_text,
            embedding_model=self.embedding_gen.model,
            embedding=embedding
        )
        
        self.db.add(mem_embed)
        self.db.commit()
        self.db.refresh(mem_embed)
        
        return mem_embed
    
    async def search_relevant_turns(
        self,
        session_id: str,
        query: str,
        top_k: int = 3,
        similarity_threshold: float = 0.7
    ) -> List[Dict]:
        """
        Find most relevant past conversation turns using vector similarity.
        
        Args:
            session_id: Session ID to search within
            query: Query text to find similar conversations
            top_k: Number of results to return
            similarity_threshold: Minimum similarity score (0-1)
            
        Returns:
            List of relevant conversation turns with similarity scores
        """
        # Embed the query
        query_embedding = await self.embedding_gen.embed_text(query)
        
        # Convert to string format for pgvector
        embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
        
        # Perform vector similarity search using pgvector
        # Using cosine distance operator (<=>)
        query_sql = text("""
            SELECT 
                id,
                session_id,
                turn_number,
                content_text,
                conversation_id,
                (embedding <=> :query_vec::vector) AS distance,
                1 - (embedding <=> :query_vec::vector) AS similarity
            FROM memory_embedding
            WHERE session_id = :session_id
              AND memory_type = 'session_chat'
              AND embedding IS NOT NULL
            ORDER BY embedding <=> :query_vec::vector
            LIMIT :top_k
        """)
        
        result = self.db.execute(
            query_sql,
            {
                "query_vec": embedding_str,
                "session_id": session_id,
                "top_k": top_k
            }
        )
        
        rows = result.fetchall()
        
        # Filter by threshold and format results
        relevant_turns = []
        for row in rows:
            similarity = float(row.similarity) if row.similarity else 0.0
            
            if similarity >= similarity_threshold:
                relevant_turns.append({
                    "id": row.id,
                    "turn_number": row.turn_number,
                    "content": row.content_text,
                    "conversation_id": row.conversation_id,
                    "similarity": similarity,
                    "distance": float(row.distance) if row.distance else 1.0
                })
        
        return relevant_turns
    
    def get_session_turn_count(self, session_id: str) -> int:
        """
        Get the number of conversation turns stored for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            Number of turns
        """
        count = self.db.query(MemoryEmbedding).filter(
            MemoryEmbedding.session_id == session_id,
            MemoryEmbedding.memory_type == "session_chat"
        ).count()
        
        return count
    
    def get_next_turn_number(self, session_id: str) -> int:
        """
        Get the next turn number for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            Next turn number (starts at 1)
        """
        max_turn = self.db.query(MemoryEmbedding.turn_number).filter(
            MemoryEmbedding.session_id == session_id,
            MemoryEmbedding.memory_type == "session_chat"
        ).order_by(MemoryEmbedding.turn_number.desc()).first()
        
        if max_turn and max_turn[0] is not None:
            return max_turn[0] + 1
        
        return 1
