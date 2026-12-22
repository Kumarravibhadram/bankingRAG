from config.settings import SEARCH_K, SEARCH_STRATEGY
from embedding.embedding_model import embed_texts
from retrieval.hybrid_search import hybrid_search
from retrieval.metadata_filter import build_metadata_filter
from retrieval.similarity_search import similarity_search


def retrieve(
    query: str,
    collection,
    k: int | None = None,
    loan_type: str | None = None,
    filters: dict | None = None,
    strategy: str | None = None,
    embedding_client=None,
) -> list[dict]:
    if not query.strip():
        return []

    result_count = SEARCH_K if k is None else k
    search_strategy = (strategy or SEARCH_STRATEGY).lower()
    if result_count <= 0:
        raise ValueError("k must be greater than 0")
    if search_strategy not in {"similarity", "hybrid"}:
        raise ValueError(f"Unsupported search strategy: {search_strategy}")

    query_embeddings = embed_texts([query.strip()], embedding_client)
    if len(query_embeddings) != 1:
        raise ValueError("Embedding provider did not return one query embedding")
    query_embedding = query_embeddings[0]
    matches = similarity_search(
        collection,
        query_embedding,
        k=result_count * 3 if search_strategy == "hybrid" else result_count,
        where=build_metadata_filter(loan_type, filters),
    )
    if search_strategy != "hybrid":
        return matches[:result_count]

    scores = hybrid_search(
        query,
        [match["text"] for match in matches],
        [max(0.0, match["score"]) for match in matches],
    )
    ranked = [
        {**match, "score": score}
        for match, score in zip(matches, scores)
    ]
    return sorted(ranked, key=lambda match: match["score"], reverse=True)[:result_count]