"""
Query Reranking Service
Uses cross-encoder models for better relevance ranking
"""

from typing import List, Dict, Any, Optional

try:
    from sentence_transformers import CrossEncoder
    CROSSENCODER_AVAILABLE = True
except ImportError:
    CROSSENCODER_AVAILABLE = False


class RerankingService:
    """Rerank search results using cross-encoder model"""
    
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """
        Initialize reranking service
        
        Args:
            model_name: Hugging Face model name for cross-encoder
                       Recommended: "cross-encoder/ms-marco-MiniLM-L-6-v2" (fast, good quality)
                       Alternative: "cross-encoder/ms-marco-MiniLM-L-12-v2" (slower, better quality)
        """
        self.model = None
        self.model_name = model_name
        
        if CROSSENCODER_AVAILABLE:
            try:
                print(f"Loading cross-encoder model: {model_name}...")
                self.model = CrossEncoder(model_name)
                print(f"✅ Cross-encoder model loaded successfully")
            except Exception as e:
                print(f"⚠️ Failed to load cross-encoder: {e}")
                print("Reranking will be skipped")
        else:
            print("⚠️ sentence-transformers not available, reranking disabled")
    
    def rerank(
        self,
        query: str,
        results: List[Dict[str, Any]],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Rerank search results using cross-encoder
        
        Args:
            query: User query
            results: List of search results with 'text' field
            top_k: Number of top results to return (None = all)
            
        Returns:
            Reranked results with 'rerank_score' added
        """
        if not self.model or not results:
            return results
        
        try:
            # Prepare query-document pairs
            pairs = [[query, result["text"]] for result in results]
            
            # Get relevance scores from cross-encoder
            scores = self.model.predict(pairs)
            
            # Add scores to results
            for i, result in enumerate(results):
                result["rerank_score"] = float(scores[i])
            
            # Sort by rerank score
            reranked = sorted(results, key=lambda x: x["rerank_score"], reverse=True)
            
            # Return top_k if specified
            if top_k:
                return reranked[:top_k]
            
            return reranked
            
        except Exception as e:
            print(f"Reranking error: {e}")
            return results
    
    def is_available(self) -> bool:
        """Check if reranking is available"""
        return self.model is not None


class QueryExpander:
    """Expand queries with related terms for better retrieval"""
    
    def __init__(self):
        self.expansion_rules = {
            # Add domain-specific expansion rules
            "error": ["bug", "issue", "problem", "exception"],
            "fix": ["solve", "repair", "correct", "resolve"],
            "install": ["setup", "configure", "deploy"],
            "update": ["upgrade", "patch", "modify"],
        }
    
    def expand(self, query: str) -> List[str]:
        """
        Generate expanded query variations
        
        Returns:
            List of query variations including original
        """
        queries = [query]
        
        # Simple expansion: add variations with synonyms
        words = query.lower().split()
        
        for word in words:
            if word in self.expansion_rules:
                for synonym in self.expansion_rules[word]:
                    # Create variation with synonym
                    expanded = query.lower().replace(word, synonym)
                    if expanded not in queries:
                        queries.append(expanded)
        
        # Add query without stop words (basic)
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
        filtered_words = [w for w in words if w not in stop_words]
        if len(filtered_words) < len(words) and filtered_words:
            queries.append(' '.join(filtered_words))
        
        return queries[:3]  # Limit to 3 variations
    
    def extract_intent(self, query: str) -> Dict[str, Any]:
        """
        Extract intent from query (basic implementation)
        
        Returns:
            Dict with intent type and entities
        """
        query_lower = query.lower()
        
        # Detect question type
        if any(q in query_lower for q in ["what", "where", "when", "who", "why", "how"]):
            intent_type = "question"
        elif any(q in query_lower for q in ["show", "list", "find", "search"]):
            intent_type = "retrieval"
        elif any(q in query_lower for q in ["explain", "describe", "tell"]):
            intent_type = "explanation"
        else:
            intent_type = "general"
        
        return {
            "type": intent_type,
            "is_question": intent_type == "question",
            "needs_specific_answer": intent_type in ["question", "retrieval"]
        }
