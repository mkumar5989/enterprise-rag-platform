from fastapi import APIRouter

from app.api.routes import chat, documents, health, mcp


api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(mcp.router, prefix="/mcp", tags=["MCP"])
