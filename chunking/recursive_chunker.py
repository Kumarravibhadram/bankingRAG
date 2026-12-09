# This module handles recursively chunking text into smaller pieces based on a specified chunk size.

class RecursiveChunker:

    def __init__(self, chunk_size):
        self.chunk_size = chunk_size
        self.overlap = 200

    def set_overlap(self, overlap):
        self.overlap = overlap

    def chunk_text(self, text):
        if len(text) <= self.chunk_size:
            return [text]
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end])
            start = end
        return chunks

        # read tehe file 