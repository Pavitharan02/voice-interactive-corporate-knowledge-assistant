from typing import List, Tuple
from pathlib import Path
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import SentenceTransformerEmbeddings
from config import PDF_DOCS_DIR

class ChatbotRAG:
    """Retrieval-Augmented Generation system for document-based question answering"""
    
    def __init__(self):
        self.embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = None
        self.documents_loaded = False
        self._setup_rag()
    
    def _setup_rag(self):
        """Initialize RAG system with PDF documents"""
        try:
            # Load and process documents
            documents = []
            
            # Load PDF documents
            for pdf_file in PDF_DOCS_DIR.glob("*.pdf"):
                try:
                    loader = PyPDFLoader(str(pdf_file))
                    loaded_docs = loader.load()
                    documents.extend(loaded_docs)
                    print(f"Loaded PDF: {pdf_file.name}")
                    for doc in loaded_docs:
                        print(f"--- Page content from {pdf_file.name} ---\n{doc.page_content[:500]}\n")
                except Exception as e:
                    print(f"Error loading PDF {pdf_file.name}: {e}")
            
            # Load text documents
            for txt_file in PDF_DOCS_DIR.glob("*.txt"):
                try:
                    loader = TextLoader(str(txt_file))
                    documents.extend(loader.load())
                    print(f"Loaded text file: {txt_file.name}")
                except Exception as e:
                    print(f"Error loading text file {txt_file.name}: {e}")
            
            if documents:
                # Split documents into chunks
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1000,
                    chunk_overlap=200
                )
                texts = text_splitter.split_documents(documents)
                
                # Create vector store
                self.vector_store = FAISS.from_documents(texts, self.embeddings)
                self.documents_loaded = True
                print(f"RAG system initialized with {len(documents)} documents and {len(texts)} chunks")
            else:
                print("No documents found. RAG system will use fallback mode.")
                
        except Exception as e:
            print(f"Error setting up RAG: {e}")
            self.documents_loaded = False
    
    def reload_documents(self):
        """Reload documents from the PDF directory"""
        self._setup_rag()
    
    def get_relevant_context(self, query: str, k: int = 3) -> Tuple[str, List[str]]:
        """Get relevant context for a query"""
        if not self.vector_store or not self.documents_loaded:
            return "", []
        
        try:
            # Search for relevant documents
            docs = self.vector_store.similarity_search(query, k=k)
            
            # Combine relevant content
            context = "\n\n".join([doc.page_content for doc in docs])
            
            # Extract source information
            sources = []
            for doc in docs:
                source = doc.metadata.get("source", "Unknown")
                filename = Path(source).name
                if filename not in sources:
                    sources.append(filename)
            
            # Debug: Print what context was found
            print(f"Query: {query}")
            print(f"Found {len(docs)} relevant chunks")
            print(f"Context preview: {context[:200]}...")
            print(f"Sources: {sources}")
            
            return context, sources
            
        except Exception as e:
            print(f"Error retrieving context: {e}")
            return "", []
    
    def get_document_list(self) -> List[dict]:
        """Get list of available documents"""
        docs = []
        for doc_file in PDF_DOCS_DIR.glob("*.pdf"):
            docs.append({
                "filename": doc_file.name,
                "size": doc_file.stat().st_size,
                "type": "pdf"
            })
        for doc_file in PDF_DOCS_DIR.glob("*.txt"):
            docs.append({
                "filename": doc_file.name,
                "size": doc_file.stat().st_size,
                "type": "text"
            })
        return docs
