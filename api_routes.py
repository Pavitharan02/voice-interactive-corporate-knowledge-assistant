from pathlib import Path
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from models import (
    TranscriptionResponse, ChatbotResponse, TextRequest, 
    DocumentInfo, UploadResponse, StatusResponse, SessionInfo
)
from audio_processing import AudioProcessor
from llm_service import LLMService
from conversation_memory import ConversationMemory
from rag_system import ChatbotRAG
from config import AUDIO_DIR, PDF_DOCS_DIR

def create_routes(
    audio_processor: AudioProcessor,
    llm_service: LLMService,
    conversation_memory: ConversationMemory,
    rag_system: ChatbotRAG
) -> APIRouter:
    """Create and configure API routes"""
    
    router = APIRouter()
    
    @router.post("/transcribe-audio", response_model=TranscriptionResponse)
    async def transcribe_audio(audio_file: UploadFile = File(...)):
        """Transcribe audio file to text using Whisper"""
        transcription = await audio_processor.transcribe_audio(audio_file)
        return TranscriptionResponse(transcription=transcription)
    
    @router.post("/process-audio", response_model=ChatbotResponse)
    async def process_audio(audio_file: UploadFile = File(...)):
        """
        Process audio file through the voice chatbot pipeline:
        1. Transcribe audio to text using Whisper
        2. Process with LLM for conversational response
        3. Convert response to speech using TTS
        """
        if not audio_processor.validate_audio_file(audio_file):
            raise HTTPException(status_code=400, detail="File must be an audio file (.wav, .mp3, etc.)")
        
        try:
            # Step 1: Transcribe audio using Whisper
            transcription = await audio_processor.transcribe_audio(audio_file)
            
            # Step 2: Process with LLM (with memory)
            response_text, sources, session_id = llm_service.get_chatbot_response_with_memory(transcription)
            
            # Step 3: Convert response to speech using TTS
            audio_url = audio_processor.generate_audio_response(response_text)
            
            return ChatbotResponse(
                transcription=transcription,
                response_text=response_text,
                audio_url=audio_url,
                sources_used=sources if sources else None,
                session_id=session_id
            )
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
    
    @router.post("/process-text", response_model=ChatbotResponse)
    async def process_text(request: TextRequest):
        """
        Process text message through the chatbot pipeline:
        1. Use the provided text directly
        2. Process with LLM for conversational response (with memory)
        3. Convert response to speech using TTS
        """
        try:
            user_input = request.message.strip()
            
            if not user_input:
                raise HTTPException(status_code=400, detail="Message cannot be empty.")
            
            # Step 1: Process with LLM (with memory)
            response_text, sources, session_id = llm_service.get_chatbot_response_with_memory(user_input, request.session_id)
            
            # Step 2: Convert response to speech using TTS
            audio_url = audio_processor.generate_audio_response(response_text)
            
            return ChatbotResponse(
                transcription=user_input,  # For text input, transcription is the same as input
                response_text=response_text,
                audio_url=audio_url,
                sources_used=sources if sources else None,
                session_id=session_id
            )
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
    
    @router.get("/audio/{filename}")
    async def get_audio(filename: str):
        """Serve generated audio files"""
        audio_path = AUDIO_DIR / filename
        
        if not audio_path.exists():
            raise HTTPException(status_code=404, detail="Audio file not found")
        
        return FileResponse(
            path=str(audio_path),
            media_type="audio/mpeg",
            filename=filename
        )
    
    @router.get("/")
    async def root():
        """Health check endpoint"""
        return {"message": "Offline Voice-Powered Chatbot API is running"}
    
    @router.get("/health")
    async def health_check():
        """API health status"""
        return {"status": "healthy", "service": "Offline Voice Chatbot with RAG using Ollama"}
    
    @router.get("/conversations", response_model=SessionInfo)
    async def get_conversation_info():
        """Get information about active conversation sessions"""
        return conversation_memory.get_session_info()
    
    @router.delete("/conversations/{session_id}", response_model=StatusResponse)
    async def clear_conversation(session_id: str):
        """Clear a specific conversation session"""
        if conversation_memory.clear_session(session_id):
            return StatusResponse(
                message=f"Conversation session {session_id} cleared", 
                status="success"
            )
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    
    @router.delete("/conversations", response_model=StatusResponse)
    async def clear_all_conversations():
        """Clear all conversation sessions"""
        conversation_memory.clear_all_sessions()
        return StatusResponse(message="All conversation sessions cleared", status="success")
    
    @router.get("/documents")
    async def list_documents():
        """List available PDF documents"""
        docs = rag_system.get_document_list()
        return {"documents": docs}
    
    @router.post("/reload-documents", response_model=StatusResponse)
    async def reload_documents():
        """Reload documents and rebuild vector store"""
        try:
            rag_system.reload_documents()
            return StatusResponse(message="Documents reloaded successfully", status="success")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reloading documents: {str(e)}")
    
    @router.post("/upload-document", response_model=UploadResponse)
    async def upload_document(file: UploadFile = File(...)):
        """Upload a PDF or text document to the RAG system"""
        
        # Validate file type
        if not file.content_type or not file.content_type.startswith(('application/pdf', 'text/plain')):
            raise HTTPException(status_code=400, detail="File must be a PDF or text file")
        
        try:
            # Save uploaded file
            file_path = PDF_DOCS_DIR / file.filename
            
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Reload documents to include the new file
            rag_system.reload_documents()
            
            return UploadResponse(
                message=f"Document '{file.filename}' uploaded and indexed successfully",
                filename=file.filename,
                status="success"
            )
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")
    
    return router
