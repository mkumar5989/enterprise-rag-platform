from app.services.embeddings import embedding_provider


def test_embedding_is_deterministic_and_normalized():
    first = embedding_provider.embed("hello enterprise rag")
    second = embedding_provider.embed("hello enterprise rag")
    assert first == second
    norm = sum(value * value for value in first) ** 0.5
    assert abs(norm - 1.0) < 1e-6
