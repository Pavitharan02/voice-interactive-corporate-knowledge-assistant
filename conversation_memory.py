import uuid
from typing import Optional, List, Dict
from datetime import datetime, timedelta
from models import ConversationMessage
from config import MAX_CONVERSATION_LENGTH, MAX_CONTEXT_TOKENS, SESSION_TIMEOUT_HOURS

class ConversationSession:
    """Manages conversation memory for a chat session"""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.messages: List[ConversationMessage] = []
        self.created_at = datetime.now()
        self.last_accessed = datetime.now()
    
    def add_message(self, role: str, content: str, sources: Optional[List[str]] = None):
        """Add a message to the conversation history"""
        message = ConversationMessage(
            role=role,
            content=content,
            timestamp=datetime.now(),
            sources=sources
        )
        self.messages.append(message)
        self.last_accessed = datetime.now()
        
        # Trim conversation if it gets too long
        self._trim_conversation()
    
    def _trim_conversation(self):
        """Trim conversation to stay within limits"""
        if len(self.messages) > MAX_CONVERSATION_LENGTH * 2:  # *2 because each exchange has user + assistant
            # Keep the most recent messages
            self.messages = self.messages[-MAX_CONVERSATION_LENGTH * 2:]
    
    def get_conversation_context(self) -> List[Dict]:
        """Get conversation history formatted for the LLM"""
        context_messages = []
        
        for message in self.messages:
            context_messages.append({
                "role": message.role,
                "content": message.content
            })
        
        # Estimate token count (rough approximation: 1 token ≈ 4 characters)
        total_chars = sum(len(msg["content"]) for msg in context_messages)
        estimated_tokens = total_chars // 4
        
        # Trim from the beginning if context is too long
        while estimated_tokens > MAX_CONTEXT_TOKENS and len(context_messages) > 2:
            removed_msg = context_messages.pop(0)
            estimated_tokens -= len(removed_msg["content"]) // 4
        
        return context_messages
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        return datetime.now() - self.last_accessed > timedelta(hours=SESSION_TIMEOUT_HOURS)

class ConversationMemory:
    """Manages multiple conversation sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, ConversationSession] = {}
    
    def get_or_create_session(self, session_id: Optional[str] = None) -> ConversationSession:
        """Get existing session or create a new one"""
        if session_id is None:
            session_id = str(uuid.uuid4())
        
        # Clean up expired sessions
        self._cleanup_expired_sessions()
        
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationSession(session_id)
        
        return self.sessions[session_id]
    
    def _cleanup_expired_sessions(self):
        """Remove expired sessions"""
        expired_sessions = [
            sid for sid, session in self.sessions.items() 
            if session.is_expired()
        ]
        for sid in expired_sessions:
            del self.sessions[sid]
    
    def get_session_info(self) -> Dict:
        """Get information about active sessions"""
        self._cleanup_expired_sessions()
        return {
            "active_sessions": len(self.sessions),
            "sessions": {
                sid: {
                    "created_at": session.created_at.isoformat(),
                    "last_accessed": session.last_accessed.isoformat(),
                    "message_count": len(session.messages)
                }
                for sid, session in self.sessions.items()
            }
        }
    
    def clear_session(self, session_id: str) -> bool:
        """Clear a specific conversation session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def clear_all_sessions(self):
        """Clear all conversation sessions"""
        self.sessions.clear()
