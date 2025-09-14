from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TranscriptionResponse(BaseModel):
    transcription: str

class ChatbotResponse(BaseModel):
    transcription: str
    response_text: str
    audio_url: Optional[str] = None
    sources_used: Optional[List[str]] = None
    session_id: Optional[str] = None

class TextRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ConversationMessage(BaseModel):
    role: str  # "user" or "assistant" 
    content: str
    timestamp: datetime
    sources: Optional[List[str]] = None

class DocumentInfo(BaseModel):
    filename: str
    size: int
    type: str

class UploadResponse(BaseModel):
    message: str
    filename: str
    status: str

class StatusResponse(BaseModel):
    message: str
    status: str

class SessionInfo(BaseModel):
    active_sessions: int
    sessions: dict
