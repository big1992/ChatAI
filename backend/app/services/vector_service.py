"""
Vector Search Service with Semantic Similarity
"""

import numpy as np
from typing import List, Dict, Any
from sklearn.metrics.pairwise import cosine_similarity
from app.services.chat_service import ChatService
from app.core.config import settings


class VectorService:
    def __init__(self):
        self.chat_service = ChatService()
        self.chunks: List[Dict[str, Any]] = []
        self.embeddings: List[List[float]] = []
        self.documents: Dict[str, Any] = {}
    
    async def add_document(
        self,
        file_id: str,
        filename: str,
        content: str,
        file_size: int,
        department: str = "General"
    ) -> Dict[str, Any]:
        """Add document to vector store"""
        # Split into chunks
        chunks = self._chunk_text(content)
        
        # Generate embeddings for each chunk
        chunk_data = []
        for i, chunk in enumerate(chunks):
            embedding = await self.chat_service.generate_embedding(chunk)
            
            chunk_info = {
                "id": f"{file_id}_chunk_{i}",
                "text": chunk,
                "embedding": embedding,
                "metadata": {
                    "fileId": file_id,
                    "filename": filename,
                    "chunkIndex": i
                }
            }
            
            self.chunks.append(chunk_info)
            self.embeddings.append(embedding)
            chunk_data.append(chunk_info)
        
        # Store document metadata
        self.documents[file_id] = {
            "id": file_id,
            "filename": filename,
            "size": file_size,
            "department": department,
            "chunksCount": len(chunks),
            "chunkIds": [c["id"] for c in chunk_data]
        }
        
        return {
            "fileId": file_id,
            "chunksCount": len(chunks)
        }
    
    async def search(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.3
    ) -> List[Dict[str, Any]]:
        """Search for relevant chunks"""
        if not self.chunks:
            return []
        
        # Generate query embedding
        query_embedding = await self.chat_service.generate_embedding(query)
        
        # Calculate similarities
        similarities = cosine_similarity(
            [query_embedding],
            self.embeddings
        )[0]
        
        # Get top k results above threshold
        results = []
        for i, similarity in enumerate(similarities):
            if similarity >= threshold:
                results.append({
                    "chunk": self.chunks[i],
                    "similarity": float(similarity)
                })
        
        # Sort by similarity
        results.sort(key=lambda x: x["similarity"], reverse=True)
        results = results[:top_k]
        
        # Format results
        return [
            {
                "text": r["chunk"]["text"],
                "similarity": r["similarity"],
                "metadata": r["chunk"]["metadata"]
            }
            for r in results
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        return {
            "totalDocuments": len(self.documents),
            "totalChunks": len(self.chunks)
        }
    
    def get_files(self) -> List[Dict[str, Any]]:
        """Get all indexed files"""
        return list(self.documents.values())
    
    def delete_document(self, file_id: str) -> bool:
        """Delete document from vector store"""
        if file_id not in self.documents:
            return False
        
        # Get chunk IDs
        chunk_ids = self.documents[file_id]["chunkIds"]
        
        # Remove chunks and embeddings
        self.chunks = [c for c in self.chunks if c["id"] not in chunk_ids]
        
        # Rebuild embeddings list
        self.embeddings = [c["embedding"] for c in self.chunks]
        
        # Remove document
        del self.documents[file_id]
        
        return True
    
    def _chunk_text(self, text: str) -> List[str]:
        """Split text into chunks"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        
        for word in words:
            word_size = len(word) + 1  # +1 for space
            
            if current_size + word_size > settings.MAX_CHUNK_SIZE:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                    # Keep overlap
                    overlap_words = current_chunk[-settings.CHUNK_OVERLAP:]
                    current_chunk = overlap_words + [word]
                    current_size = sum(len(w) + 1 for w in current_chunk)
                else:
                    chunks.append(word)
                    current_chunk = []
                    current_size = 0
            else:
                current_chunk.append(word)
                current_size += word_size
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
