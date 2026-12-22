from dataclasses import dataclass
from pathlib import Path

from ingestion.csv_loader import load_csv
from ingestion.docx_loader import load_docx
from ingestion.pdf_loader import load_pdf


@dataclass(frozen=True)
class Document:
    text: str
    page: int | None = None

def load_document(path: Path) -> list[Document]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return [Document(text=text, page=page) for text, page in load_pdf(path)]
    if suffix == ".docx":
        return [Document(text=text, page=page) for text, page in load_docx(path)]
    if suffix == ".csv":
        return [Document(text=text, page=page) for text, page in load_csv(path)]
    raise ValueError(f"Unsupported file type: {path.suffix}")

class WordLoader:
    @staticmethod
    def load_word(file_path: str | Path) -> list[str]:
        return [text for text, _ in load_docx(Path(file_path))]
