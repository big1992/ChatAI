"""
Conversation Management API Routes
"""

from fastapi import APIRouter, HTTPException

from app.schemas import (
    ConversationsListResponse,
    ConversationDetailResponse,
    ErrorResponse
)
from app.services.conversation_service import ConversationService

router = APIRouter()

# Initialize service
conversation_service = ConversationService()


@router.get("", response_model=ConversationsListResponse)
async def list_conversations():
    """
    Get list of all conversations
    """
    try:
        conversations = await conversation_service.get_all_conversations()
        return ConversationsListResponse(data=conversations)
        
    except Exception as e:
        print(f"List conversations error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(conversation_id: str):
    """
    Get specific conversation with all messages
    """
    try:
        conversation = await conversation_service.get_conversation(conversation_id)
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return ConversationDetailResponse(data=conversation)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Get conversation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """
    Delete a conversation
    """
    try:
        success = await conversation_service.delete_conversation(conversation_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"success": True, "data": {"deleted": True}}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Delete conversation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
