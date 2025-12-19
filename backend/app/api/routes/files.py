"""
File Upload API Routes
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import os
from uuid import uuid4
from datetime import datetime
import aiofiles

from app.schemas import FileUploadResponse, FilesListResponse, ErrorResponse
from app.services import get_vector_service
from app.core.config import settings

router = APIRouter()

# Get singleton service instance
vector_service = get_vector_service()



@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    extractedText: Optional[str] = Form(None),
    department: Optional[str] = Form("General")
):
    """
    Upload file and index for RAG search
    Client can send pre-extracted text (from OCR) or let server extract
    """
    try:
        # Validate file type
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in settings.SUPPORTED_FILE_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Supported: {', '.join(settings.SUPPORTED_FILE_TYPES)}"
            )
        
        # Generate file ID
        file_id = str(uuid4())
        
        # Create upload directory
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        # Save file
        file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{file_ext}")
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        file_size = len(content)
        
        # Extract text or use provided text
        if extractedText:
            # Use client-provided text (from frontend OCR)
            text = extractedText
        else:
            # Extract text on server
            text = await _extract_text(file_path, file_ext, content)
        
        # Add to enhanced vector store (with all RAG features)
        result = await vector_service.add_document(
            file_id=file_id,
            filename=file.filename,
            content=text,
            file_bytes=content,
            file_size=file_size,
            department=department
        )
        
        # Check for errors from enhanced service
        if not result.get("success", True):
            error_msg = result.get("error", "Unknown error")
            raise HTTPException(status_code=400, detail=error_msg)
        
        return FileUploadResponse(data={
            "id": file_id,
            "filename": file.filename,
            "size": file_size,
            "department": department,
            "uploadedAt": datetime.now().isoformat(),
            "chunksCount": result.get("chunksCount", 0),
            "metadata": result.get("metadata", {})
        })
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"Upload error: {e}")
        print(f"Full traceback:\n{error_detail}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("", response_model=FilesListResponse)
async def list_files():
    """
    Get list of all uploaded files and vector search stats
    """
    try:
        files = vector_service.get_files()
        stats = vector_service.get_stats()
        
        # Add uploadedAt timestamp to files
        for file in files:
            file["uploadedAt"] = datetime.now().isoformat()
        
        return FilesListResponse(data={
            "files": files,
            "stats": stats
        })
        
    except Exception as e:
        print(f"List files error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    """
    Delete file from vector store and filesystem
    """
    try:
        # Delete from vector store
        success = vector_service.delete_document(file_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Delete file from filesystem
        for ext in settings.SUPPORTED_FILE_TYPES:
            file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
            if os.path.exists(file_path):
                os.remove(file_path)
                break
        
        return {"success": True, "data": {"deleted": True}}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Delete error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def _extract_text(file_path: str, file_ext: str, content: bytes) -> str:
    """
    Extract text from file based on type
    For now, only handles text files. PDF/Image handled by client OCR
    """
    # Text-based files
    if file_ext in ['.txt', '.md', '.log']:
        return content.decode('utf-8', errors='ignore')
    
    # JSON
    elif file_ext == '.json':
        import json
        data = json.loads(content.decode('utf-8'))
        return json.dumps(data, indent=2, ensure_ascii=False)
    
    # CSV
    elif file_ext == '.csv':
        return content.decode('utf-8', errors='ignore')
    
    # PDF (should be handled by client, but fallback)
    elif file_ext == '.pdf':
        return "[PDF - Please enable client-side OCR for better results]"
    
    # Images (should be handled by client)
    elif file_ext in ['.png', '.jpg', '.jpeg']:
        return "[Image - Please enable client-side OCR]"
    
    else:
        return content.decode('utf-8', errors='ignore')
