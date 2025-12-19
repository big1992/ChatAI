"""
Test RAG Enhancements
Quick script to verify all features are working
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath('.'))

from app.services.enhanced_vector_service import EnhancedVectorService
from app.core.config import settings


async def test_rag_features():
    """Test all RAG enhancements"""
    
    print("🧪 Testing RAG Enhancements\n")
    print("=" * 60)
    
    # Initialize service
    print("\n1. Initializing Enhanced Vector Service...")
    vector_service = EnhancedVectorService()
    
    # Check stats
    print("\n2. Checking Statistics...")
    stats = vector_service.get_stats()
    print(f"   Vector DB: {stats.get('vectorDb')}")
    print(f"   Chunking Strategy: {stats.get('chunking')}")
    print(f"   Hybrid Search: {stats.get('hybridSearch')}")
    print(f"   Reranking: {stats.get('reranking')}")
    print(f"   Preprocessing: {stats.get('preprocessing')}")
    print(f"   Total Documents: {stats.get('totalDocuments', 0)}")
    print(f"   Total Chunks: {stats.get('totalChunks', 0)}")
    
    # Test document upload
    print("\n3. Testing Document Upload...")
    test_text = """
    # Python Best Practices
    
    ## Code Quality
    Always write clean, readable code. Use meaningful variable names and follow PEP 8 guidelines.
    
    ## Testing
    Write unit tests for all critical functions. Use pytest for testing framework.
    
    ## Documentation
    Document all public functions and classes. Use docstrings with type hints.
    """
    
    result = await vector_service.add_document(
        file_id="test_001",
        filename="python_guide.md",
        content=test_text,
        file_bytes=test_text.encode('utf-8'),
        file_size=len(test_text),
        department="IT"
    )
    
    if result.get("success"):
        print(f"   ✅ Document added successfully")
        print(f"   Chunks created: {result.get('chunksCount', 0)}")
        metadata = result.get('metadata', {})
        print(f"   Language: {metadata.get('language', 'unknown')}")
        print(f"   Quality: {metadata.get('quality_score', 0):.2f}")
    else:
        print(f"   ❌ Failed: {result.get('error')}")
    
    # Test search
    print("\n4. Testing Enhanced Search...")
    queries = [
        "How to write clean code?",
        "testing best practices",
        "documentation guidelines"
    ]
    
    for query in queries:
        print(f"\n   Query: '{query}'")
        results = await vector_service.search(query, top_k=3, threshold=0.2)
        
        if results:
            print(f"   Found {len(results)} results:")
            for i, r in enumerate(results, 1):
                print(f"   [{i}] Similarity: {r['similarity']:.3f}")
                print(f"       Text: {r['text'][:80]}...")
                scores = r.get('scores', {})
                if scores.get('rerank'):
                    print(f"       Rerank score: {scores['rerank']:.3f}")
                if scores.get('rrf'):
                    print(f"       RRF score: {scores['rrf']:.4f}")
        else:
            print("   No results found")
    
    # Cleanup
    print("\n5. Cleaning Up...")
    deleted = vector_service.delete_document("test_001")
    print(f"   {'✅' if deleted else '❌'} Test document deleted")
    
    print("\n" + "=" * 60)
    print("✅ All tests complete!\n")


if __name__ == "__main__":
    asyncio.run(test_rag_features())
