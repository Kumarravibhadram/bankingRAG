def similarity_search(
    collection,
    query_embedding: list[float],
    k: int = 5,
    where: dict | None = None,
) -> list[dict]:
    if not query_embedding:
        raise ValueError("query_embedding must not be empty")
    if k <= 0:
        raise ValueError("k must be greater than 0")

    options = {
        "query_embeddings": [query_embedding],
        "n_results": k,
        "include": ["documents", "metadatas", "distances"],
    }
    if where:
        options["where"] = where

    results = collection.query(**options)
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    matches = []
    for index, document_id in enumerate(ids):
        if index >= len(documents):
            break
        metadata = metadatas[index] if index < len(metadatas) else None
        distance = distances[index] if index < len(distances) else None
        matches.append({
            "id": document_id,
            "text": documents[index],
            "metadata": metadata or {},
            "score": 1.0 - distance if distance is not None else 0.0,
        })
    return matches