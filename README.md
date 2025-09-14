# Voice-Powered Chatbot with RAG

A sophisticated voice-powered chatbot application with Retrieval-Augmented Generation (RAG) capabilities, built with FastAPI backend and React frontend.

## Project Structure

The project has been refactored into a modular architecture for better maintainability:

```
├── main.py                 # Main application entry point
├── config.py              # Configuration and constants
├── models.py              # Pydantic models for API requests/responses
├── conversation_memory.py # Conversation session management
├── rag_system.py          # RAG implementation with FAISS and LangChain
├── audio_processing.py    # Audio transcription and TTS handling
├── llm_service.py         # LLM interactions with Ollama
├── api_routes.py          # API route definitions
├── requirements.txt       # Python dependencies
├── audio_files/          # Generated TTS audio files
├── pdf_documents/        # Uploaded documents for RAG
└── client/               # React frontend
    ├── src/
    │   ├── App.js        # Main React component
    │   ├── App.css       # Styling
    │   └── ...
    └── package.json
```

## Module Overview

### Core Modules

- **`main.py`**: Application entry point, creates FastAPI app and includes routes
- **`config.py`**: Centralized configuration including model settings, paths, and prompts
- **`models.py`**: Pydantic models for type safety and API documentation

### Business Logic Modules

- **`conversation_memory.py`**: Manages conversation sessions with memory and expiration
- **`rag_system.py`**: Handles document loading, embedding, and similarity search
- **`audio_processing.py`**: Audio transcription (Whisper) and text-to-speech (gTTS)
- **`llm_service.py`**: LLM interactions using Ollama with RAG and memory integration

### API Layer

- **`api_routes.py`**: All API endpoint definitions with proper error handling

## Features

- **Voice Input**: Audio transcription using OpenAI Whisper
- **Text Input**: Direct text message processing
- **RAG System**: Document-based question answering with FAISS vector store
- **Conversation Memory**: Session-based conversation history with token management
- **Text-to-Speech**: Audio responses using Google Text-to-Speech
- **Document Upload**: PDF and text file upload for RAG knowledge base
- **Session Management**: Create, track, and clear conversation sessions

## Setup and Installation

1. **Backend Setup**:
   ```bash
   # Create virtual environment
   python -m venv myvenv
   myvenv\Scripts\activate  # Windows
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Start the server
   python main.py
   ```

2. **Frontend Setup**:
   ```bash
   cd client
   npm install
   npm start
   ```

3. **Ollama Setup**:
   - Install Ollama from https://ollama.ai
   - Pull the required model: `ollama pull deepseek-r1:8b`

## Environment Variables

Create a `.env` file:
```env
OLLAMA_MODEL=deepseek-r1:8b
HOST=0.0.0.0
PORT=8000
```

## API Endpoints

- `POST /transcribe-audio` - Transcribe audio to text
- `POST /process-audio` - Full audio processing pipeline
- `POST /process-text` - Process text messages
- `GET /audio/{filename}` - Serve generated audio files
- `GET /conversations` - Get session information
- `DELETE /conversations/{session_id}` - Clear specific session
- `DELETE /conversations` - Clear all sessions
- `GET /documents` - List uploaded documents
- `POST /upload-document` - Upload new documents
- `POST /reload-documents` - Reload document index

## Benefits of Modular Structure

1. **Separation of Concerns**: Each module has a single responsibility
2. **Maintainability**: Easier to update and modify specific functionality
3. **Testability**: Individual modules can be tested in isolation
4. **Scalability**: Components can be replaced or scaled independently
5. **Code Reusability**: Modules can be reused across different projects
6. **Better Error Handling**: Centralized error handling in each module

## Development

To add new features:
1. Add new models to `models.py`
2. Implement business logic in appropriate modules
3. Add API routes in `api_routes.py`
4. Update configuration in `config.py` if needed

The modular structure makes it easy to extend functionality without affecting other parts of the system.
