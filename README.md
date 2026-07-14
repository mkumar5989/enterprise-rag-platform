# Enterprise RAG Platform

Portfolio-ready Retrieval-Augmented Generation (RAG) API built with FastAPI.

## Features

- FastAPI REST API with OpenAPI/Swagger
- PDF and text document upload
- Text chunking and deterministic local embeddings
- PostgreSQL + pgvector vector search
- Redis-backed rate limiting and caching
- Provider abstraction for local demo mode or OpenAI
- Source citations in every answer
- Server-Sent Events streaming endpoint
- Lightweight MCP-compatible tool manifest and tool execution endpoints
- Docker Compose
- Unit tests
- GitHub Actions CI
- Structured logging and centralized error handling

## Architecture

```text
Client
  |
  v
FastAPI API
  |---- Document ingestion ----> PDF/Text parser -> Chunker -> Embeddings
  |                                                 |
  |                                                 v
  |                                           PostgreSQL/pgvector
  |
  |---- Question answering ----> Vector search -> Context builder -> LLM provider
  |
  |---- Cache / rate limit ----> Redis
```

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

## Demo Flow

1. Upload a document:

```bash
curl -X POST http://localhost:8000/api/v1/documents \
  -F "file=@sample.pdf"
```

2. Ask a question:

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What are the main findings?","top_k":5}'
```

## LLM Modes

### Local Demo Mode

Default. No API key required. It returns a grounded extractive answer from retrieved chunks.

```env
LLM_PROVIDER=local
```

### OpenAI Mode

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4.1-mini
```

## MCP-Compatible Endpoints

- `GET /api/v1/mcp/tools`
- `POST /api/v1/mcp/tools/search_documents`
- `POST /api/v1/mcp/tools/ask_documents`

These endpoints expose the RAG capabilities as tool-like operations and can be adapted to a full MCP transport.

## Tests

```bash
pip install -r requirements.txt
pytest
```

## Security Notes

- Never commit `.env`
- Use a managed secret store in production
- Add authentication before exposing publicly
- Validate allowed document types and file size
- Run malware scanning for public uploads

## License

MIT
