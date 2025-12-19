"""
Enhanced Vector Search Service with All RAG Improvements
Integrates: ChromaDB persistence, advanced chunking, hybrid search, reranking, preprocessing
"""

import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime
import os

from app.services.chat_service import ChatService
from app.services.vector_db import VectorDatabase
from app.services.chunking import ChunkingService
from app.services.hybrid_search import HybridSearchService
from app.services.reranking_service import RerankingService, QueryExpander
from app.services.preprocessing_service import DocumentPreprocessor
from app.core.config import settings


class EnhancedVectorService:
    """
    Enhanced Vector Service with all RAG improvements
    - Persistent vector database (ChromaDB)
    - Advanced chunking strategies
    - Hybrid search (BM25 + Vector)
    - Query reranking with cross-encoder
    - Document preprocessing
    """
    
    def __init__(self):
        print("🚀 Initializing Enhanced Vector Service...")
        
        # Core services
        self.chat_service = ChatService()
        
        # Vector database (persistent)
        try:
            self.vector_db = VectorDatabase(
                persist_directory=settings.CHROMA_PERSIST_DIR,
                collection_name=settings.COLLECTION_NAME
            )
            print("✅ Vector database initialized")
        except Exception as e:
            print(f"⚠️ Vector database init failed: {e}")
            self.vector_db = None
        
        # Chunking service
        self.chunking_service = ChunkingService(
            strategy=settings.CHUNKING_STRATEGY,
            max_chunk_size=settings.MAX_CHUNK_SIZE,
            min_chunk_size=settings.MIN_CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        print(f"✅ Chunking service initialized (strategy: {settings.CHUNKING_STRATEGY})")
        
        # Hybrid search
        if settings.ENABLE_HYBRID_SEARCH:
            self.hybrid_search = HybridSearchService()
            print("✅ Hybrid search enabled")
        else:
            self.hybrid_search = None
        
        # Reranking
        if settings.ENABLE_RERANKING:
            self.reranker = RerankingService(model_name=settings.RERANK_MODEL)
        else:
            self.reranker = None
        
        # Query expansion
        if settings.ENABLE_QUERY_EXPANSION:
            self.query_expander = QueryExpander()
        else:
            self.query_expander = None
        
        # Preprocessing
        if settings.ENABLE_PREPROCESSING:
            self.preprocessor = DocumentPreprocessor()
            self.file_hashes = set()  # Track for duplicate detection
        else:
            self.preprocessor = None
        
        # Load existing file hashes
        self._load_existing_hashes()
        
        print("✅ Enhanced Vector Service ready!")
    
    def _load_existing_hashes(self):
        """Load file hashes from existing documents"""
        if not self.vector_db or not self.preprocessor:
            return
        
        try:
            files = self.vector_db.get_all_files()
            for file in files:
                file_hash = file.get('file_hash')
                if file_hash:
                    self.file_hashes.add(file_hash)
        except:
            pass
    
    async def add_document(
        self,
        file_id: str,
        filename: str,
        content: str,
        file_bytes: bytes,
        file_size: int,
        department: str = "General"
    ) -> Dict[str, Any]:
        """
        Add document to vector store with all enhancements
        
        Returns:
            Dict with file_id, chunks_count, and metadata
        """
        try:
            # Step 1: Preprocess if enabled
            if self.preprocessor:
                preprocessed = self.preprocessor.preprocess(
                    text=content,
                    filename=filename,
                    file_content=file_bytes,
                    department=department
                )
                
                # Check for duplicates
                if settings.CHECK_DUPLICATES:
                    file_hash = preprocessed["metadata"]["file_hash"]
                    if self.preprocessor.check_duplicate(file_hash, self.file_hashes):
                        return {
                            "success": False,
                            "error": "Duplicate file detected",
                            "fileId": file_id
                        }
                    self.file_hashes.add(file_hash)
                
                # Check quality
                if preprocessed["metadata"]["quality_score"] < settings.MIN_QUALITY_SCORE:
                    print(f"⚠️ Low quality document: {preprocessed['metadata']['quality_score']}")
                
                content = preprocessed["text"]
                base_metadata = preprocessed["metadata"]
            else:
                base_metadata = {
                    "filename": filename,
                    "department": department,
                    "file_hash": None
                }
            
            # Step 2: Chunk text using advanced strategy
            file_ext = os.path.splitext(filename)[1].lower()
            chunks = self.chunking_service.chunk_text(
                text=content,
                file_type=file_ext,
                preserve_structure=True
            )
            
            if not chunks:
                return {
                    "success": False,
                    "error": "No chunks created from document",
                    "fileId": file_id
                }
            
            # Step 3: Generate embeddings for each chunk
            chunk_ids = []
            embeddings = []
            texts = []
            metadatas = []
            
            for chunk in chunks:
                # Validate chunk size (embedding model limit: 8192 tokens)
                chunk_text = chunk.text
                
                # Estimate token count (rough: 1 token ≈ 4 characters)
                estimated_tokens = len(chunk_text) // 4
                
                # If too large, split it further
                if estimated_tokens > 8000:  # Leave safety margin
                    print(f"⚠️ Chunk too large ({estimated_tokens} tokens), splitting...")
                    # Simple split by half
                    mid = len(chunk_text) // 2
                    chunks_to_process = [
                        chunk_text[:mid],
                        chunk_text[mid:]
                    ]
                else:
                    chunks_to_process = [chunk_text]
                
                for idx, text_part in enumerate(chunks_to_process):
                    try:
                        embedding = await self.chat_service.generate_embedding(text_part)
                    except Exception as e:
                        print(f"⚠️ Failed to embed chunk {chunk.chunk_index}: {e}")
                        # Skip this chunk and continue
                        continue
                    
                    chunk_id = f"{file_id}_chunk_{chunk.chunk_index}_{idx}"
                    metadata = {
                        **base_metadata,
                        "fileId": file_id,
                        "chunkIndex": chunk.chunk_index,
                        "chunk_type": chunk.metadata.get("type", "unknown"),
                        "file_size": file_size,
                        "uploaded_at": datetime.now().isoformat()
                    }
                    
                    chunk_ids.append(chunk_id)
                    embeddings.append(embedding)
                    texts.append(text_part)
                    metadatas.append(metadata)
            
            # Step 4: Add to ChromaDB
            if self.vector_db:
                result = self.vector_db.add_chunks(
                    chunk_ids=chunk_ids,
                    embeddings=embeddings,
                    texts=texts,
                    metadatas=metadatas
                )
                
                if not result.get("success"):
                    return {
                        "success": False,
                        "error": result.get("error", "Unknown database error"),
                        "fileId": file_id
                    }
            
            # Step 5: Update hybrid search index
            if self.hybrid_search:
                self.hybrid_search.update_index(texts, metadatas)
            
            return {
                "success": True,
                "fileId": file_id,
                "chunksCount": len(chunks),
                "metadata": base_metadata
            }
            
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            print(f"Add document error: {e}")
            print(f"Full traceback:\n{error_detail}")
            return {
                "success": False,
                "error": str(e),
                "fileId": file_id
            }
    
    async def search(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.3,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Enhanced search with all improvements
        """
        try:
            if not self.vector_db:
                return []
            
            # Step 1: Query expansion (if enabled)
            queries = [query]
            if self.query_expander:
                queries = self.query_expander.expand(query)
            
            # Step 2: Vector search for each query variation
            all_vector_results = []
            for q in queries:
                query_embedding = await self.chat_service.generate_embedding(q)
                
                # Increase top_k for reranking
                search_k = settings.RERANK_TOP_K if self.reranker else top_k
                
                results = self.vector_db.search(
                    query_embedding=query_embedding,
                    top_k=search_k * 2,  # Get more for hybrid search
                    filter_metadata=filter_metadata
                )
                
                all_vector_results.extend(results)
            
            # Deduplicate by chunk ID
            seen_ids = set()
            unique_results = []
            for result in all_vector_results:
                if result["id"] not in seen_ids:
                    unique_results.append(result)
                    seen_ids.add(result["id"])
            
            # Filter by threshold
            filtered_results = [
                r for r in unique_results
                if r.get("similarity", 0) >= threshold
            ]
            
            # Step 3: Hybrid search (if enabled)
            if self.hybrid_search and self.hybrid_search.bm25_index:
                filtered_results = self.hybrid_search.search(
                    query=query,
                    vector_results=filtered_results,
                    top_k=settings.RERANK_TOP_K if self.reranker else top_k,
                    alpha=settings.HYBRID_SEARCH_ALPHA
                )
            
            # Step 4: Reranking (if enabled)
            if self.reranker and self.reranker.is_available():
                filtered_results = self.reranker.rerank(
                    query=query,
                    results=filtered_results,
                    top_k=top_k
                )
            else:
                filtered_results = filtered_results[:top_k]
            
            # Format results
            return [
                {
                    "text": r["text"],
                    "similarity": r.get("similarity", r.get("rrf_score", 0)),
                    "metadata": r["metadata"],
                    "scores": {
                        "vector": r.get("similarity"),
                        "bm25_rank": r.get("bm25_rank"),
                        "rrf": r.get("rrf_score"),
                        "rerank": r.get("rerank_score")
                    }
                }
                for r in filtered_results
            ]
            
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        stats = {
            "vectorDb": "ChromaDB" if self.vector_db else "None",
            "chunking": settings.CHUNKING_STRATEGY,
            "hybridSearch": settings.ENABLE_HYBRID_SEARCH,
            "reranking": settings.ENABLE_RERANKING,
            "preprocessing": settings.ENABLE_PREPROCESSING
        }
        
        if self.vector_db:
            db_stats = self.vector_db.get_stats()
            stats.update(db_stats)
        else:
            stats["totalDocuments"] = 0
            stats["totalChunks"] = 0
        
        if self.hybrid_search:
            hybrid_stats = self.hybrid_search.get_stats()
            stats["bm25"] = hybrid_stats
        
        return stats
    
    def get_files(self) -> List[Dict[str, Any]]:
        """Get all indexed files"""
        if self.vector_db:
            return self.vector_db.get_all_files()
        return []
    
    def delete_document(self, file_id: str) -> bool:
        """Delete document from all indexes"""
        try:
            # Remove from vector DB
            if self.vector_db:
                success = self.vector_db.delete_by_file_id(file_id)
                if not success:
                    return False
            
            # Remove from hybrid search
            if self.hybrid_search:
                self.hybrid_search.remove_documents(file_id)
            
            # Remove file hash
            if self.preprocessor:
                # Would need to track file_id -> hash mapping
                pass
            
            return True
            
        except Exception as e:
            print(f"Delete error: {e}")
            return False
