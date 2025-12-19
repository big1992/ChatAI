"""
Services Package
Exports singleton instances of services
"""

from app.services.enhanced_vector_service import EnhancedVectorService

# Singleton instance of the enhanced vector service
# This ensures all routes use the same persistent vector database
_vector_service_instance = None


def get_vector_service() -> EnhancedVectorService:
    """
    Get singleton instance of the enhanced vector service
    Ensures persistence across requests
    """
    global _vector_service_instance
    if _vector_service_instance is None:
        _vector_service_instance = EnhancedVectorService()
    return _vector_service_instance
