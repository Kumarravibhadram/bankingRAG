import re


class CitationError(ValueError):
    pass


def label_sources(documents: list[dict]) -> list[dict]:
    sources = []
    for index, document in enumerate(documents, start=1):
        metadata = document.get("metadata") or {}
        title = (
            metadata.get("document_title")
            or metadata.get("filename")
            or document.get("title")
            or f"Reference {index}"
        )
        page = document.get("page", metadata.get("page"))
        if isinstance(page, int) and page < 1:
            page = None
        sources.append(
            {
                "id": document.get("id", str(index)),
                "label": f"Source {index}",
                "title": str(title),
                "filename": str(metadata.get("filename") or title),
                "loan_type": metadata.get("loan_type"),
                "page": page,
                "score": document.get("score"),
                "text": str(document.get("text") or ""),
            }
        )
    return sources


def get_sources(documents: list[dict]) -> list[dict]:
    return label_sources(documents)


def cited_sources(answer: str, sources: list[dict]) -> list[dict]:
    labels = set(re.findall(r"\[Source \d+\]", answer))
    available = {f"[{source['label']}]": source for source in sources}
    if not labels or not labels <= available.keys():
        raise CitationError("The generated answer has missing or invalid citations")
    return [source for source in sources if f"[{source['label']}]" in labels]