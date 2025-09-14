import re
from typing import Optional, Tuple, List
import ollama
from conversation_memory import ConversationMemory
from rag_system import ChatbotRAG
from config import OLLAMA_MODEL, CHATBOT_PROMPT_TEMPLATE, RAG_PROMPT_TEMPLATE

class LLMService:
    """Handles LLM interactions with conversation memory and RAG"""
    
    def __init__(self, conversation_memory: ConversationMemory, rag_system: ChatbotRAG):
        self.ollama_client = ollama.Client()
        self.conversation_memory = conversation_memory
        self.rag_system = rag_system
        print(f"Using Ollama model: {OLLAMA_MODEL}")
        print("Ready to use Ollama for offline LLM processing!")
    
    def clean_response_text(self, text: str) -> str:
        """Remove thinking tags and other unwanted formatting from response text"""
        # Remove <think>...</think> tags and their content
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove any other common unwanted tags
        text = re.sub(r'</?thinking>.*?</thinking>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'</?reasoning>.*?</reasoning>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Clean up extra whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)  # Multiple newlines to double newlines
        text = text.strip()
        
        return text
    
    def get_chatbot_response_with_memory(self, user_input: str, session_id: Optional[str] = None) -> Tuple[str, List[str], str]:
        """Get chatbot response using Ollama with RAG and conversation memory"""
        # Get or create conversation session
        session = self.conversation_memory.get_or_create_session(session_id)
        
        # Get relevant context from documents
        context, sources = self.rag_system.get_relevant_context(user_input)
        
        # Get conversation history
        conversation_context = session.get_conversation_context()
        
        # Format conversation history for the prompt
        conversation_history = ""
        if conversation_context:
            conversation_history = "\n".join([
                f"{msg['role'].title()}: {msg['content']}" 
                for msg in conversation_context
            ])
        
        # Choose prompt template based on whether we have context
        if context:
            prompt = RAG_PROMPT_TEMPLATE.format(
                context=context, 
                conversation_history=conversation_history,
                user_input=user_input
            )
        else:
            prompt = CHATBOT_PROMPT_TEMPLATE.format(
                context="No specific documents available.", 
                conversation_history=conversation_history,
                user_input=user_input
            )
        
        try:
            # Build messages list for Ollama
            messages = []
            
            # Add conversation context if available
            if conversation_context:
                messages.extend(conversation_context)
            
            # Add the current user message with RAG context
            messages.append({"role": "user", "content": prompt})
            
            response = self.ollama_client.chat(
                model=OLLAMA_MODEL,
                messages=messages
            )
            
            response_text = response['message']['content']
            
            # Clean the response text to remove thinking tags
            response_text = self.clean_response_text(response_text)
            
            # Add user message and assistant response to session memory
            session.add_message("user", user_input)
            session.add_message("assistant", response_text, sources)
            
            return (
                response_text if response_text else "I apologize, but I couldn't generate a response. Please try again.", 
                sources,
                session.session_id
            )
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I apologize, but an error occurred while generating a response. Please try again.", [], session.session_id
