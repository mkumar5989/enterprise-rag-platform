import asyncio
import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.chat import ChatRequest, ChatResponse, Source
from app.services.llm import get_llm_provider
from app.services.retrieval import search_chunks


router = APIRouter()


def build_context(results: list[dict]) -> str:
    return "\n\n".join(
        f"[Source: {item['filename']} | Chunk {item['chunk_index']}]\n{item['content']}"
        for item in results
    )


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    session: AsyncSession = Depends(get_session),
) -> ChatResponse:
    results = await search_chunks(session, payload.question, payload.top_k)
    answer = await get_llm_provider().answer(payload.question, build_context(results))

    sources = [
        Source(
            document_id=item["document_id"],
            filename=item["filename"],
            chunk_index=item["chunk_index"],
            excerpt=item["content"][:300],
            score=round(item["score"], 4),
        )
        for item in results
    ]
    return ChatResponse(answer=answer, sources=sources)


@router.post("/stream")
async def stream_chat(
    payload: ChatRequest,
    session: AsyncSession = Depends(get_session),
):
    results = await search_chunks(session, payload.question, payload.top_k)
    answer = await get_llm_provider().answer(payload.question, build_context(results))

    async def generate():
        for token in answer.split():
            yield f"data: {json.dumps({'token': token + ' '})}\n\n"
            await asyncio.sleep(0.01)
        yield f"data: {json.dumps({'done': True, 'sources': results})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
