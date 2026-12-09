# This module handles splitting text all the pdf word and other documents into smaller chunks
    

from os import path


class TextSplitter:

    def __init__(self, chunk_size):
        self.chunk_size = chunk_size

    def split_text(self, text):
        chunks = []
        for i in range(0, len(text), self.chunk_size):
            chunks.append(text[i:i+self.chunk_size])
        return chunks   