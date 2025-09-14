import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import our modules
from config import API_HOST, API_PORT, CORS_ORIGINS
from conversation_memory import ConversationMemory
from rag_system import ChatbotRAG
from audio_processing import AudioProcessor
from llm_service import LLMService
from api_routes import create_routes

def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    app = FastAPI(title="Voice-Powered Chatbot", version="1.0.0")
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Initialize components
    conversation_memory = ConversationMemory()
    rag_system = ChatbotRAG()
    audio_processor = AudioProcessor()
    llm_service = LLMService(conversation_memory, rag_system)
    
    # Create and include routes
    router = create_routes(audio_processor, llm_service, conversation_memory, rag_system)
    app.include_router(router)
    
    return app

# Create the app instance
app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host=API_HOST, port=API_PORT)
