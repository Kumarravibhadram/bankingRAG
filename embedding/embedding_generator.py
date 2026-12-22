from openai import OpenAI

from config.embedding_config import EMBEDDING_BATCH_SIZE
from embedding.embedding_model import embed_texts


def generate_embeddings(
    texts: list[str],
    client: OpenAI | None = None,
) -> list[list[float]]:
    embeddings = []
    for i in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        batch = texts[i:i + EMBEDDING_BATCH_SIZE]
        embeddings.extend(embed_texts(batch, client))
    return embeddings


class EmbeddingGenerator:
    @staticmethod
    def generate_embedding(text_chunk: str) -> list[float]:
        return embed_texts([text_chunk])[0]
