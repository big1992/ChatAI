"""
Chat API Routes
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any

from app.schemas import ChatRequest, ChatResponse, ErrorResponse
from app.services.chat_service import ChatService
from app.services import get_vector_service
from app.services.function_service import FunctionService
from app.services.conversation_service import ConversationService

router = APIRouter()

# Initialize services
chat_service = ChatService()
vector_service = get_vector_service()  # Use singleton
function_service = FunctionService()
conversation_service = ConversationService()



@router.post("", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """
    Send a chat message and get RAG-enhanced response
    """
    try:
        # Get or create conversation
        if request.conversationId:
            conversation = await conversation_service.get_conversation(request.conversationId)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            conversation = await conversation_service.create_conversation()
        
        # Add user message
        await conversation_service.add_message(
            conversation["id"], 
            "user", 
            request.message
        )
        
        # Get conversation history
        messages = await conversation_service.get_messages(conversation["id"])
        
        # Format messages for OpenAI
        chat_messages = []
        for msg in messages:
            if msg["role"] == "function":
                chat_messages.append({
                    "role": "function",
                    "name": msg.get("metadata", {}).get("functionName", "unknown"),
                    "content": msg["content"]
                })
            else:
                chat_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        # RAG: Auto vector search
        context_info = None
        stats = vector_service.get_stats()
        
        if stats.get("totalChunks", 0) > 0:
            search_results = await vector_service.search(request.message, top_k=5, threshold=0.3)
            
            if search_results:
                context = "\n\n---\n\n".join([
                    f"[Document {idx + 1}: {r['metadata']['filename']} "
                    f"(Relevance: {r['similarity'] * 100:.1f}%)]\n{r['text']}"
                    for idx, r in enumerate(search_results)
                ])
                
                chat_messages.append({
                    "role": "system",
                    "content": (
                        f"You have access to the following relevant documents. "
                        f"Use them to answer the user's question. "
                        f"Always cite which document you're referencing:\n\n{context}\n\n"
                        f"Remember to cite your sources when using information from these documents."
                    )
                })
                
                context_info = [
                    {
                        "text": r["text"][:200] + "...",
                        "similarity": r["similarity"],
                        "source": r["metadata"]["filename"],
                        "scores": r.get("scores", {})  # Include all search scores
                    }
                    for r in search_results
                ]
        
        # Get function definitions
        functions = function_service.get_function_definitions()
        
        # Generate response with function calling
        response = await chat_service.generate_with_functions(chat_messages, functions)
        
        # Process function calls if any
        function_results = None
        if response.get("tool_calls"):
            function_results = await function_service.process_tool_calls(response["tool_calls"])
            
            # Add function results to conversation
            for result in function_results:
                await conversation_service.add_message(
                    conversation["id"],
                    "function",
                    str(result),
                    {"functionName": result["functionName"]}
                )
            
            # Generate final response
            function_messages = chat_messages + [
                {"role": "assistant", "content": response.get("content", ""), "tool_calls": response["tool_calls"]},
                *[
                    {
                        "role": "tool",
                        "tool_call_id": r["toolCallId"],
                        "content": str(r["result"])
                    }
                    for r in function_results
                ]
            ]
            
            final_response = await chat_service.generate_response(function_messages)
            
            # Add assistant response
            await conversation_service.add_message(
                conversation["id"],
                "assistant",
                final_response["content"]
            )
            
            return ChatResponse(data={
                "conversationId": conversation["id"],
                "message": final_response["content"],
                "functionCalls": function_results,
                "context": context_info,
                "ragEnabled": context_info is not None,
                "usage": final_response.get("usage")
            })
        
        # No function calls
        await conversation_service.add_message(
            conversation["id"],
            "assistant",
            response["content"]
        )
        
        return ChatResponse(data={
            "conversationId": conversation["id"],
            "message": response["content"],
            "context": context_info,
            "ragEnabled": context_info is not None,
            "usage": response.get("usage")
        })
        
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """
    Delete a specific conversation
    """
    try:
        success = await conversation_service.delete_conversation(conversation_id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        return {"success": True, "message": "Conversation deleted"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Delete conversation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("")
async def clear_all_conversations():
    """
    Clear all conversation history
    """
    try:
        count = await conversation_service.clear_all_conversations()
        return {"success": True, "message": f"Deleted {count} conversations"}
    except Exception as e:
        print(f"Clear conversations error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
