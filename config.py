import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Model configuration
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'deepseek-r1:8b')

# Memory configuration
MAX_CONVERSATION_LENGTH = 20  # Maximum number of message pairs to keep
MAX_CONTEXT_TOKENS = 8000  # Approximate token limit for context window
SESSION_TIMEOUT_HOURS = 24  # Session timeout in hours

# File paths
AUDIO_DIR = Path("audio_files")
PDF_DOCS_DIR = Path("pdf_documents")

# Create directories for storing files
for dir_path in [AUDIO_DIR, PDF_DOCS_DIR]:
    dir_path.mkdir(exist_ok=True)

# API configuration
API_HOST = os.getenv('HOST', '0.0.0.0')
API_PORT = int(os.getenv('PORT', '8000'))

# CORS origins - should be restricted in production
CORS_ORIGINS = ["*"]  # In production, set this to your frontend's URL

# Prompt templates
CHATBOT_PROMPT_TEMPLATE = """
You are a helpful and friendly AI assistant. Use the following context from documents (if available) to provide accurate, helpful, and engaging responses to user questions and requests.
Be conversational and supportive while maintaining a helpful tone. Try to keep responses concise and to the point in a small paragraph format.

Context from documents: {context}

Previous conversation (if any):
{conversation_history}

User question: {user_input}

Response:
"""

RAG_PROMPT_TEMPLATE = """
You are a helpful and friendly learning assistant. Use the following context from documents to provide accurate, helpful, and engaging responses to user questions and requests.
Be conversational and supportive while maintaining a helpful tone.

Context from documents:
{context}

Previous conversation (if any):
{conversation_history}

User question: {user_input}

Based on the context provided above and our previous conversation, please provide a helpful response:
"""
