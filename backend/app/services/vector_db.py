"""
ChromaDB Vector Database Service
Provides persistent vector storage with metadata filtering
"""

from typing import List, Dict, Any, Optional
import os

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False


class VectorDatabase:
    """ChromaDB wrapper for persistent vector storage"""
    
    def __init__(
        self,
        persist_directory: str = "./chroma_data",
        collection_name: str = "chatai_documents"
    ):
        if not CHROMADB_AVAILABLE:
            raise ImportError("ChromaDB not installed. Run: pip install chromadb")
        
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            print(f"✅ Loaded existing collection '{collection_name}' with {self.collection.count()} documents")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "ChatAI RAG document chunks"}
            )
            print(f"✅ Created new collection '{collection_name}'")
    
    def add_chunks(
        self,
        chunk_ids: List[str],
        embeddings: List[List[float]],
        texts: List[str],
        metadatas: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Add document chunks to the vector database
        
        Args:
            chunk_ids: Unique IDs for each chunk
            embeddings: Vector embeddings for each chunk
            texts: Text content of each chunk
            metadatas: Metadata dictionaries for each chunk
            
        Returns:
            Dict with operation results
        """
        try:
            self.collection.add(
                ids=chunk_ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas
            )
            
            return {
                "success": True,
                "chunks_added": len(chunk_ids),
                "total_chunks": self.collection.count()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar chunks using vector similarity
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter_metadata: Optional metadata filters (e.g., {"department": "IT"})
            
        Returns:
            List of search results with text, metadata, and similarity scores
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=filter_metadata if filter_metadata else None
            )
            
            # Format results
            formatted_results = []
            if results and results['ids'] and len(results['ids']) > 0:
                for i in range(len(results['ids'][0])):
                    formatted_results.append({
                        "id": results['ids'][0][i],
                        "text": results['documents'][0][i],
                        "metadata": results['metadatas'][0][i],
                        "similarity": 1.0 - results['distances'][0][i]  # ChromaDB uses distance, convert to similarity
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def delete_by_file_id(self, file_id: str) -> bool:
        """Delete all chunks belonging to a file"""
        try:
            # Query all chunks with this file_id
            results = self.collection.get(
                where={"fileId": file_id}
            )
            
            if results and results['ids']:
                self.collection.delete(ids=results['ids'])
                return True
            
            return False
        except Exception as e:
            print(f"Delete error: {e}")
            return False
    
    def get_file_chunks(self, file_id: str) -> List[Dict[str, Any]]:
        """Get all chunks for a specific file"""
        try:
            results = self.collection.get(
                where={"fileId": file_id}
            )
            
            formatted_results = []
            if results and results['ids']:
                for i in range(len(results['ids'])):
                    formatted_results.append({
                        "id": results['ids'][i],
                        "text": results['documents'][i],
                        "metadata": results['metadatas'][i]
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Get chunks error: {e}")
            return []
    
    def get_all_files(self) -> List[Dict[str, Any]]:
        """Get list of all unique files in the database"""
        try:
            # Get all metadata
            results = self.collection.get()
            
            # Group by fileId
            files_dict = {}
            if results and results['metadatas']:
                for metadata in results['metadatas']:
                    file_id = metadata.get('fileId')
                    if file_id and file_id not in files_dict:
                        files_dict[file_id] = {
                            "id": file_id,
                            "filename": metadata.get('filename', 'Unknown'),
                            "department": metadata.get('department', 'General'),
                            "size": metadata.get('file_size', 0),
                            "uploadedAt": metadata.get('uploaded_at', ''),
                            "language": metadata.get('language', 'unknown'),
                            "chunksCount": 0
                        }
                    
                    if file_id:
                        files_dict[file_id]["chunksCount"] += 1
            
            return list(files_dict.values())
        except Exception as e:
            print(f"Get files error: {e}")
            return []
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            total_chunks = self.collection.count()
            files = self.get_all_files()
            
            return {
                "totalDocuments": len(files),
                "totalChunks": total_chunks,
                "collectionName": self.collection_name,
                "persistDirectory": self.persist_directory
            }
        except Exception as e:
            print(f"Get stats error: {e}")
            return {
                "totalDocuments": 0,
                "totalChunks": 0,
                "error": str(e)
            }
    
    def clear_all(self) -> bool:
        """Clear all documents from the collection (use with caution!)"""
        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "ChatAI RAG document chunks"}
            )
            return True
        except Exception as e:
            print(f"Clear error: {e}")
            return False
    
    def update_chunk_metadata(
        self,
        chunk_id: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """Update metadata for a specific chunk"""
        try:
            self.collection.update(
                ids=[chunk_id],
                metadatas=[metadata]
            )
            return True
        except Exception as e:
            print(f"Update metadata error: {e}")
            return False
    
    def search_by_metadata(
        self,
        filter_metadata: Dict[str, Any],
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search chunks by metadata only (no vector similarity)"""
        try:
            results = self.collection.get(
                where=filter_metadata,
                limit=limit
            )
            
            formatted_results = []
            if results and results['ids']:
                for i in range(len(results['ids'])):
                    formatted_results.append({
                        "id": results['ids'][i],
                        "text": results['documents'][i],
                        "metadata": results['metadatas'][i]
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Metadata search error: {e}")
            return []
