def split_text(text: str, chunk_size: int, overlap: int = 200) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap < 0:
        raise ValueError("overlap must be non-negative")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap

    return chunks


class RecursiveChunker:
    def __init__(self, chunk_size: int, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def set_overlap(self, overlap: int) -> None:
        if overlap < 0 or overlap >= self.chunk_size:
            raise ValueError("overlap must be non-negative and smaller than chunk_size")
        self.overlap = overlap

    def chunk_text(self, text: str) -> list[str]:
        return split_text(text, self.chunk_size, self.overlap)
