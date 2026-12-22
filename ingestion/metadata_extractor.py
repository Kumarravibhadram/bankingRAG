from pathlib import Path

from config.settings import DATA_DIR, INDEX_PATH
from ingestion.csv_loader import load_documents_index


def extract_metadata(file_path: Path) -> dict[str, str | int]:
    path = Path(file_path).resolve()
    data_directory = DATA_DIR.resolve()
    return {
        "filename": path.name,
        "file_type": path.suffix.lower().lstrip("."),
        "size_bytes": path.stat().st_size,
        "relative_path": (
            str(path.relative_to(data_directory))
            if path.is_relative_to(data_directory)
            else str(path)
        ),
    }


def load_document_index() -> list[dict[str, str]]:
    return load_documents_index(INDEX_PATH)


class MetadataExtractor:
    @staticmethod
    def extract_metadata(
        file_path: str | Path,
        file_type: str | None = None,
    ) -> dict[str, str | int]:
        metadata = extract_metadata(Path(file_path))
        if file_type is not None:
            metadata["file_type"] = file_type
        return metadata
