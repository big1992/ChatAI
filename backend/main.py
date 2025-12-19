"""
FastAPI Backend for ChatAI - Production RAG System
Main application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from app.core.config import settings
from app.api.routes import chat, files, conversations

# Startup/Shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting ChatAI FastAPI Backend...")
    print(f"📡 API Base: {settings.API_PREFIX}")
    print(f"🔑 OpenAI Model: {settings.OPENAI_MODEL}")
    yield
    # Shutdown
    print("👋 Shutting down ChatAI Backend...")

# Create FastAPI app
app = FastAPI(
    title="ChatAI API",
    description="Production-grade RAG Chat System with Vector Search",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix=f"{settings.API_PREFIX}/chat", tags=["chat"])
app.include_router(files.router, prefix=f"{settings.API_PREFIX}/files", tags=["files"])
app.include_router(conversations.router, prefix=f"{settings.API_PREFIX}/conversations", tags=["conversations"])

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "backend": "FastAPI"
    }

@app.get("/")
async def root():
    return {
        "message": "ChatAI FastAPI Backend",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
