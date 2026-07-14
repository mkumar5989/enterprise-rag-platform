from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.llm import get_llm_provider
from app.services.retrieval import search_chunks


router = APIRouter()


class ToolRequest(BaseModel):
    query: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)


@router.get("/tools")
async def tools() -> dict:
    return {
        "tools": [
            {
                "name": "search_documents",
                "description": "Search uploaded documents using semantic similarity.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "top_k": {"type": "integer", "default": 5},
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "ask_documents",
                "description": "Answer a question using uploaded documents.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "top_k": {"type": "integer", "default": 5},
                    },
                    "required": ["query"],
                },
            },
        ]
    }


@router.post("/tools/search_documents")
async def search_documents(
    payload: ToolRequest,
    session: AsyncSession = Depends(get_session),
):
    return {"results": await search_chunks(session, payload.query, payload.top_k)}


@router.post("/tools/ask_documents")
async def ask_documents(
    payload: ToolRequest,
    session: AsyncSession = Depends(get_session),
):
    results = await search_chunks(session, payload.query, payload.top_k)
    context = "\n\n".join(item["content"] for item in results)
    answer = await get_llm_provider().answer(payload.query, context)
    return {"answer": answer, "sources": results}
