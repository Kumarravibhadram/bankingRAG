from pathlib import Path

import docx


def load_docx(path: Path) -> list[tuple[str, int | None]]:
    document = docx.Document(path)
    return [
        (paragraph.text, None)
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]