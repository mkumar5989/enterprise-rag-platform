from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Document, DocumentChunk
from app.services.embeddings import embedding_provider


async def search_chunks(session: AsyncSession, query: str, top_k: int) -> list[dict]:
    query_embedding = embedding_provider.embed(query)
    distance = DocumentChunk.embedding.cosine_distance(query_embedding)

    statement = (
        select(DocumentChunk, Document.filename, distance.label("distance"))
        .join(Document, Document.id == DocumentChunk.document_id)
        .order_by(distance)
        .limit(top_k)
    )
    rows = (await session.execute(statement)).all()

    results: list[dict] = []
    for chunk, filename, raw_distance in rows:
        distance_value = float(raw_distance or 0)
        results.append(
            {
                "document_id": str(chunk.document_id),
                "filename": filename,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "score": max(0.0, 1.0 - distance_value),
            }
        )
    return results
