"""
Configuration settings for ChatAI FastAPI Backend
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # API Settings
    API_PREFIX: str = "/api"
    HOST: str = "0.0.0.0"
    PORT: int = 3001
    DEBUG: bool = True
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ]
    
    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "./uploads"
    SUPPORTED_FILE_TYPES: List[str] = [
        ".txt", ".md", ".json", ".csv", ".log", 
        ".pdf", ".png", ".jpg", ".jpeg"
    ]
    
    # Vector Database (ChromaDB)
    VECTOR_DB_TYPE: str = "chromadb"
    CHROMA_PERSIST_DIR: str = "./chroma_data"
    COLLECTION_NAME: str = "chatai_documents"
    
    # Chunking Strategy
    CHUNKING_STRATEGY: str = "sentence"  # Options: "sentence", "paragraph", "recursive", "word"
    MIN_CHUNK_SIZE: int = 100
    MAX_CHUNK_SIZE: int = 500  # Reduced to prevent token overflow (embedding limit: 8192 tokens)
    CHUNK_OVERLAP: int = 50
    
    # Search Configuration
    SIMILARITY_THRESHOLD: float = 0.3
    TOP_K_RESULTS: int = 5
    
    # Hybrid Search
    ENABLE_HYBRID_SEARCH: bool = True
    HYBRID_SEARCH_ALPHA: float = 0.5  # 0.0 = full BM25, 1.0 = full vector, 0.5 = balanced
    
    # Reranking
    ENABLE_RERANKING: bool = False  # Temporarily disabled for faster startup
    RERANK_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    RERANK_TOP_K: int = 10  # Rerank top N results before final selection
    
    # Query Expansion
    ENABLE_QUERY_EXPANSION: bool = False  # Set to True for multi-query retrieval
    
    # Document Preprocessing
    ENABLE_PREPROCESSING: bool = True
    DETECT_LANGUAGE: bool = True
    CHECK_DUPLICATES: bool = True
    MIN_QUALITY_SCORE: float = 0.3  # Minimum quality score to accept document
    
    # Storage
    CONVERSATIONS_DIR: str = "./conversations"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()

