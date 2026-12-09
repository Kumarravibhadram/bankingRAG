# This module manages the embedding generation process using the EmbeddingGenerator.    
from embedding.embedding_generator import EmbeddingGenerator

class EmbeddingManager:

    @staticmethod
    def get_embedding(text_chunk):
        return EmbeddingGenerator.generate_embedding(text_chunk)