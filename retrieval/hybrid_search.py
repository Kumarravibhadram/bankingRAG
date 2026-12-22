import re
from collections import Counter


def _tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def lexical_search(query: str, documents: list[str]) -> list[float]:
    query_counts = Counter(_tokens(query))
    scores = []
    for doc in documents:
        document_counts = Counter(_tokens(doc))
        scores.append(
            float(
                sum(
                    document_counts[token] * count
                    for token, count in query_counts.items()
                )
            )
        )
    return scores


def hybrid_search(
    query: str,
    documents: list[str],
    vector_scores: list[float] | None = None,
) -> list[float]:
    lexical_scores = list(lexical_search(query, documents))
    if not lexical_scores:
        return []

    max_lexical_score = max(lexical_scores)
    normalized_lexical = [
        score / max_lexical_score if max_lexical_score else 0.0
        for score in lexical_scores
    ]
    if vector_scores is None:
        vector_scores = [0.0] * len(documents)
    if len(vector_scores) != len(documents):
        raise ValueError("vector_scores must match the number of documents")

    return [
        (lexical_score + vector_score) / 2
        for lexical_score, vector_score in zip(normalized_lexical, vector_scores)
    ]