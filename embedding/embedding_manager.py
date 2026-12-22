from embedding.embedding_generator import generate_embeddings


def embed_batch(texts: list[str], client=None) -> list[list[float]]:
    return generate_embeddings(texts, client)


class EmbeddingManager:
    @staticmethod
    def get_embedding(text_chunk: str) -> list[float]:
        return embed_batch([text_chunk])[0]