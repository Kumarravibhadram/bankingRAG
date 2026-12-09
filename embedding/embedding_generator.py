from embedding.embedding_model import EmbeddingModel    

class EmbeddingGenerator:

    @staticmethod
    def generate_embedding(text_chunk):
        return EmbeddingModel.generate_embedding(text_chunk)
