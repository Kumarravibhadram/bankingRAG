from chunking.recursive_chunker import split_text


class TextSplitter:
    def __init__(self, chunk_size: int, overlap: int = 0):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split_text(self, text: str) -> list[str]:
        return split_text(text, self.chunk_size, self.overlap)