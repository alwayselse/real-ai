"""
Context Manager Service
Manages conversation context to prevent context rot
Implements rolling window and summarization strategies
"""
from typing import List, Dict, Optional
from app.db.models.conversation_log import ConversationLog
from app.services.session_manager import SessionManager


class ContextManager:
    """Manages conversation context for prompt assembly"""
    
    def __init__(self, session_manager: SessionManager):
        self.session_manager = session_manager
    
    def get_context_for_prompt(
        self, 
        session_id: str, 
        max_messages: int = 10,
        strategy: str = "rolling"
    ) -> Dict:
        """
        Get conversation context formatted for prompt inclusion
        
        Args:
            session_id: The session to get context from
            max_messages: Maximum number of messages to include
            strategy: Context strategy ('rolling', 'summarize', 'hybrid')
        
        Returns:
            Dict with 'messages' list and 'context_text' string
        """
        if strategy == "rolling":
            return self._rolling_window(session_id, max_messages)
        elif strategy == "summarize":
            return self._summarize_strategy(session_id, max_messages)
        elif strategy == "hybrid":
            return self._hybrid_strategy(session_id, max_messages)
        else:
            return self._rolling_window(session_id, max_messages)
    
    def _rolling_window(
        self, 
        session_id: str, 
        max_messages: int
    ) -> Dict:
        """
        Rolling window: Keep only the N most recent messages
        Simple and effective for most use cases
        """
        messages = self.session_manager.get_recent_messages(
            session_id, 
            count=max_messages
        )
        
        context_text = self._format_messages_as_text(messages)
        
        return {
            "messages": [self._message_to_dict(msg) for msg in messages],
            "context_text": context_text,
            "strategy": "rolling",
            "message_count": len(messages)
        }
    
    def _summarize_strategy(
        self, 
        session_id: str, 
        max_messages: int
    ) -> Dict:
        """
        Summarization: Keep recent messages + summary of older ones
        TODO: Implement LLM-based summarization in future version
        For now, falls back to rolling window
        """
        # For initial implementation, use rolling window
        # Future: Generate summary of older messages using LLM
        return self._rolling_window(session_id, max_messages)
    
    def _hybrid_strategy(
        self, 
        session_id: str, 
        max_messages: int
    ) -> Dict:
        """
        Hybrid: Recent messages + important historical context
        TODO: Use embeddings to find semantically relevant past messages
        For now, falls back to rolling window
        """
        # For initial implementation, use rolling window
        # Future: Use vector search to find relevant past messages
        return self._rolling_window(session_id, max_messages)
    
    def _format_messages_as_text(self, messages: List[ConversationLog]) -> str:
        """Format messages as readable text for prompt inclusion"""
        if not messages:
            return ""
        
        lines = []
        for msg in messages:
            lines.append(f"User: {msg.user_query}")
            lines.append(f"Assistant: {msg.ai_answer}")
            lines.append("")  # Empty line between exchanges
        
        return "\n".join(lines).strip()
    
    def _message_to_dict(self, msg: ConversationLog) -> Dict:
        """Convert ConversationLog to dict for API response"""
        return {
            "request_id": msg.request_id,
            "turn_number": msg.turn_number,
            "user_query": msg.user_query,
            "ai_answer": msg.ai_answer,
            "confidence_score": msg.confidence_score,
            "created_at": msg.created_at.isoformat() if msg.created_at else None,
            "model_id": msg.model_id
        }
    
    def estimate_token_count(self, text: str) -> int:
        """
        Rough token count estimation (1 token ≈ 4 characters)
        For more accurate counting, integrate tiktoken in future
        """
        return len(text) // 4
    
    def should_truncate_context(
        self, 
        context_text: str, 
        max_tokens: int = 4000
    ) -> bool:
        """Check if context exceeds token limit"""
        estimated_tokens = self.estimate_token_count(context_text)
        return estimated_tokens > max_tokens
    
    def get_adaptive_context(
        self,
        session_id: str,
        max_tokens: int = 4000
    ) -> Dict:
        """
        Adaptively adjust context window to fit token budget
        Start with 10 messages, reduce if exceeds limit
        """
        for message_count in [10, 7, 5, 3, 1]:
            context = self._rolling_window(session_id, message_count)
            
            if not self.should_truncate_context(
                context["context_text"], 
                max_tokens
            ):
                return context
        
        # If even 1 message is too long, return empty context
        return {
            "messages": [],
            "context_text": "",
            "strategy": "adaptive",
            "message_count": 0,
            "warning": "Context exceeds token limit"
        }
