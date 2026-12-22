from pathlib import Path

import pymupdf


def load_pdf(path: Path) -> list[tuple[str, int]]:
    with pymupdf.open(path) as document:
        pages = []
        for page_number, page in enumerate(document, start=1):
            text = page.get_text()
            if text.strip():
                pages.append((text, page_number))
        return pages


class PDFLoader:
    @staticmethod
    def load_pdf(file_path: str | Path) -> list[tuple[str, int]]:
        return load_pdf(Path(file_path))