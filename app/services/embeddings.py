import hashlib
import math
import re

from app.core.config import settings


class LocalEmbeddingProvider:
    """Deterministic hashing-based embedding suitable for demos and tests."""

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * settings.embedding_dimension
        tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % settings.embedding_dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


embedding_provider = LocalEmbeddingProvider()
