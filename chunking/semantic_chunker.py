import math

from chunking.recursive_chunker import split_text


def cosine_similarity(vec1: list[float], vec2: list[float]) -> float:
    if not vec1 or not vec2:
        raise ValueError("Vectors must not be empty")
    if len(vec1) != len(vec2):
        raise ValueError("Vectors must be of the same length")
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude1 = math.sqrt(sum(a * a for a in vec1))
    magnitude2 = math.sqrt(sum(b * b for b in vec2))
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    return dot_product / (magnitude1 * magnitude2)


def semantic_split(
    text: str,
    chunk_size: int,
    overlap: int = 200,
    similarity_threshold: float = 0.8,
) -> list[str]:
    initial_chunks = split_text(text, chunk_size, overlap)
    if not initial_chunks:
        return []

    from embedding.embedding_model import embed_texts

    embeddings = embed_texts(initial_chunks)
    final_chunks = [initial_chunks[0]]
    for index, chunk in enumerate(initial_chunks[1:], start=1):
        if cosine_similarity(embeddings[index - 1], embeddings[index]) < similarity_threshold:
            final_chunks.append(chunk)
        else:
            final_chunks[-1] += " " + chunk

    return final_chunks


class SemanticChunker:
    def __init__(
        self,
        chunk_size: int,
        overlap: int = 200,
        similarity_threshold: float = 0.8,
    ):
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.similarity_threshold = similarity_threshold

    def chunk_text(self, text: str) -> list[str]:
        return semantic_split(
            text,
            self.chunk_size,
            self.overlap,
            self.similarity_threshold,
        )