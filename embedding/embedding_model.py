from openai import OpenAI

from config.embedding_config import EMBEDDING_MODEL
from config.settings import API_KEY, API_URL


def create_client() -> OpenAI:
    options = {}
    if API_KEY:
        options["api_key"] = API_KEY
    if API_URL:
        options["base_url"] = API_URL
    return OpenAI(**options)


def embed_texts(texts: list[str], client: OpenAI | None = None) -> list[list[float]]:
    if not texts:
        return []
    client = client or create_client()
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in response.data]


class EmbeddingModel:
    embeddingmodel = EMBEDDING_MODEL

    @staticmethod
    def generate_embedding(text_chunk: str) -> list[float]:
        return embed_texts([text_chunk])[0]
