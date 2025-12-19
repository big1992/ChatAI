"""
Hybrid Search Service
Combines dense vector search with sparse BM25 keyword search
"""

from typing import List, Dict, Any, Optional
import re

try:
    from rank_bm25 import BM25Okapi
    BM25_AVAILABLE = True
except ImportError:
    BM25_AVAILABLE = False


class HybridSearchService:
    """Combines dense (vector) and sparse (BM25) search"""
    
    def __init__(self):
        self.bm25_index = None
        self.corpus = []
        self.corpus_metadata = []
    
    def index_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]]
    ):
        """
        Build BM25 index for sparse keyword search
        
        Args:
            documents: List of text documents
            metadatas: List of metadata dicts (must match documents length)
        """
        if not BM25_AVAILABLE:
            print("Warning: BM25 not available, hybrid search will use vector-only")
            return
        
        self.corpus = documents
        self.corpus_metadata = metadatas
        
        # Tokenize documents
        tokenized_corpus = [self._tokenize(doc) for doc in documents]
        
        # Build BM25 index
        self.bm25_index = BM25Okapi(tokenized_corpus)
        
        print(f"✅ BM25 index built with {len(documents)} documents")
    
    def search(
        self,
        query: str,
        vector_results: List[Dict[str, Any]],
        top_k: int = 5,
        alpha: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Hybrid search combining vector and BM25 results
        
        Args:
            query: Search query
            vector_results: Results from vector search (list of dicts with 'text', 'similarity', 'metadata')
            top_k: Number of final results
            alpha: Weight for dense search (0.0 = full BM25, 1.0 = full vector, 0.5 = balanced)
            
        Returns:
            Reranked and combined results
        """
        if not BM25_AVAILABLE or not self.bm25_index:
            # Fallback to vector-only
            return vector_results[:top_k]
        
        # Get BM25 scores
        tokenized_query = self._tokenize(query)
        bm25_scores = self.bm25_index.get_scores(tokenized_query)
        
        # Create BM25 results
        bm25_results = []
        for i, score in enumerate(bm25_scores):
            if i < len(self.corpus):
                bm25_results.append({
                    "text": self.corpus[i],
                    "metadata": self.corpus_metadata[i],
                    "bm25_score": float(score)
                })
        
        # Sort BM25 results
        bm25_results.sort(key=lambda x: x["bm25_score"], reverse=True)
        bm25_results = bm25_results[:top_k * 2]  # Get more for fusion
        
        # Combine using Reciprocal Rank Fusion (RRF)
        combined_results = self._reciprocal_rank_fusion(
            vector_results,
            bm25_results,
            alpha=alpha
        )
        
        return combined_results[:top_k]
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization for BM25"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove punctuation and split
        tokens = re.findall(r'\b\w+\b', text)
        
        return tokens
    
    def _reciprocal_rank_fusion(
        self,
        vector_results: List[Dict[str, Any]],
        bm25_results: List[Dict[str, Any]],
        alpha: float = 0.5,
        k: int = 60
    ) -> List[Dict[str, Any]]:
        """
        Combine results using Reciprocal Rank Fusion
        
        RRF score = alpha * (1/(k + rank_dense)) + (1-alpha) * (1/(k + rank_sparse))
        """
        # Create lookup tables
        vector_lookup = {r["text"]: (i, r) for i, r in enumerate(vector_results)}
        bm25_lookup = {r["text"]: (i, r) for i, r in enumerate(bm25_results)}
        
        # Get all unique texts
        all_texts = set(vector_lookup.keys()) | set(bm25_lookup.keys())
        
        # Calculate RRF scores
        scored_results = []
        for text in all_texts:
            # Get ranks (default to large number if not found)
            vector_rank = vector_lookup[text][0] if text in vector_lookup else 1000
            bm25_rank = bm25_lookup[text][0] if text in bm25_lookup else 1000
            
            # Calculate RRF score
            rrf_score = (
                alpha * (1.0 / (k + vector_rank)) +
                (1.0 - alpha) * (1.0 / (k + bm25_rank))
            )
            
            # Get result object (prefer vector result for metadata)
            if text in vector_lookup:
                result = vector_lookup[text][1].copy()
            else:
                result = bm25_lookup[text][1].copy()
            
            # Add scores
            result["rrf_score"] = rrf_score
            result["vector_rank"] = vector_rank if vector_rank < 1000 else None
            result["bm25_rank"] = bm25_rank if bm25_rank < 1000 else None
            
            scored_results.append(result)
        
        # Sort by RRF score
        scored_results.sort(key=lambda x: x["rrf_score"], reverse=True)
        
        return scored_results
    
    def update_index(
        self,
        new_documents: List[str],
        new_metadatas: List[Dict[str, Any]]
    ):
        """Add new documents to the BM25 index"""
        if not BM25_AVAILABLE:
            return
        
        self.corpus.extend(new_documents)
        self.corpus_metadata.extend(new_metadatas)
        
        # Rebuild index
        tokenized_corpus = [self._tokenize(doc) for doc in self.corpus]
        self.bm25_index = BM25Okapi(tokenized_corpus)
    
    def remove_documents(self, file_id: str):
        """Remove documents from BM25 index by file_id"""
        if not BM25_AVAILABLE:
            return
        
        # Filter out documents with matching file_id
        filtered_corpus = []
        filtered_metadata = []
        
        for doc, meta in zip(self.corpus, self.corpus_metadata):
            if meta.get('fileId') != file_id:
                filtered_corpus.append(doc)
                filtered_metadata.append(meta)
        
        self.corpus = filtered_corpus
        self.corpus_metadata = filtered_metadata
        
        # Rebuild index
        if self.corpus:
            tokenized_corpus = [self._tokenize(doc) for doc in self.corpus]
            self.bm25_index = BM25Okapi(tokenized_corpus)
        else:
            self.bm25_index = None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get search statistics"""
        return {
            "bm25_available": BM25_AVAILABLE,
            "indexed_documents": len(self.corpus),
            "index_ready": self.bm25_index is not None
        }
