"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Chat Schemas
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    conversationId: Optional[str] = None


class ChatResponse(BaseModel):
    success: bool = True
    data: Dict[str, Any]


class FunctionCall(BaseModel):
    functionName: str
    arguments: Dict[str, Any]
    result: Any
    

# File Upload Schemas
class FileUploadResponse(BaseModel):
    success: bool = True
    data: Dict[str, Any]


class FileInfo(BaseModel):
    id: str
    filename: str
    size: int
    uploadedAt: datetime
    chunksCount: int


class FilesListResponse(BaseModel):
    success: bool = True
    data: Dict[str, Any]


# Conversation Schemas
class ConversationInfo(BaseModel):
    id: str
    title: str
    createdAt: datetime
    updatedAt: datetime
    messageCount: int


class ConversationsListResponse(BaseModel):
    success: bool = True
    data: List[ConversationInfo]


class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


class ConversationDetail(BaseModel):
    id: str
    title: str
    createdAt: datetime
    updatedAt: datetime
    messages: List[Message]


class ConversationDetailResponse(BaseModel):
    success: bool = True
    data: ConversationDetail


# Error Response
class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    code: Optional[int] = None
