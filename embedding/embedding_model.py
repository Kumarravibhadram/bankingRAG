# This module defines the embedding model used for generating embeddings for text chunks.
from openai import OpenAI

class EmbeddingModel:

    embeddingmodel = "text-embedding-3-small"

    @staticmethod
    def generate_embedding(text_chunk):

        response = OpenAI().embeddings.create(
            input=text_chunk,
            model=EmbeddingModel.embeddingmodel
        )
        return response.data[0].embedding