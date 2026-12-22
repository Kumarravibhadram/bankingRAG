# This module handles loading CSV files for ingestion.
import csv
from pathlib import Path


def load_csv(path: Path) -> list[tuple[str, int | None]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError(f"CSV file has no header: {path}")
        return [
            (
                "; ".join(
                    f"{field}: {value.strip()}"
                    for field, value in row.items()
                    if field and value and value.strip()
                ),
                row_number,
            )
            for row_number, row in enumerate(reader, start=1)
        ]


def load_documents_index(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required_fields = {"document_id", "filename"}
        available_fields = set(reader.fieldnames or [])
        missing_fields = required_fields - available_fields
        if missing_fields:
            raise ValueError(
                f"Missing required field(s) in {path}: {', '.join(sorted(missing_fields))}"
            )
        return [
            {field: value or "" for field, value in row.items() if field}
            for row in reader
        ]


class CSVLoader:
    @staticmethod
    def load_csv(file_path: str | Path) -> list[list[str]]:
        with Path(file_path).open(encoding="utf-8-sig", newline="") as file:
            return list(csv.reader(file))
