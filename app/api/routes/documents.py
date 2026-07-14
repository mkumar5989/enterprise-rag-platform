from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Document, DocumentChunk
from app.db.session import get_session
from app.schemas.document import DocumentResponse
from app.services.chunking import chunk_text
from app.services.embeddings import embedding_provider
from app.services.parsing import extract_text


router = APIRouter()


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
) -> DocumentResponse:
    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds configured upload limit.")

    try:
        text = extract_text(data, file.content_type or "", file.filename or "upload")
    except ValueError as exc:
        raise HTTPException(status_code=415, detail=str(exc)) from exc

    chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        raise HTTPException(status_code=422, detail="No readable text found in document.")

    document = Document(
        filename=file.filename or "upload",
        content_type=file.content_type or "application/octet-stream",
    )
    session.add(document)
    await session.flush()

    for index, content in enumerate(chunks):
        session.add(
            DocumentChunk(
                document_id=document.id,
                chunk_index=index,
                content=content,
                embedding=embedding_provider.embed(content),
            )
        )

    await session.commit()
    await session.refresh(document)

    return DocumentResponse(
        id=str(document.id),
        filename=document.filename,
        content_type=document.content_type,
        chunks_created=len(chunks),
        created_at=document.created_at,
    )
