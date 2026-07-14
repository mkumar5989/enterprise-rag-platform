from abc import ABC, abstractmethod

from openai import AsyncOpenAI

from app.core.config import settings


SYSTEM_PROMPT = """You answer only from the supplied context.
If the answer is not supported by the context, say that the uploaded documents do not contain enough information.
Keep the answer concise and factual."""


class LLMProvider(ABC):
    @abstractmethod
    async def answer(self, question: str, context: str) -> str:
        raise NotImplementedError


class LocalExtractiveProvider(LLMProvider):
    async def answer(self, question: str, context: str) -> str:
        if not context.strip():
            return "The uploaded documents do not contain enough information."
        return (
            "Based on the retrieved document context:\n\n"
            + context[:1800]
            + ("..." if len(context) > 1800 else "")
        )


class OpenAIProvider(LLMProvider):
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def answer(self, question: str, context: str) -> str:
        response = await self.client.responses.create(
            model=settings.openai_model,
            instructions=SYSTEM_PROMPT,
            input=f"Context:\n{context}\n\nQuestion: {question}",
        )
        return response.output_text


def get_llm_provider() -> LLMProvider:
    if settings.llm_provider.lower() == "openai":
        return OpenAIProvider()
    return LocalExtractiveProvider()
