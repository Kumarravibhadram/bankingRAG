import hashlib

from embedding.embedding_generator import generate_embeddings


def get_collection(client, collection_name: str):
    return client.get_or_create_collection(name=collection_name)


def index_documents(
    client,
    collection_name: str,
    documents: list[dict],
    embedding_client=None,
    replace_document_ids: set[str] | None = None,
) -> None:
    if not documents and not replace_document_ids:
        return

    collection = get_collection(client, collection_name)
    ids = []
    texts = []
    metadatas = []
    ids_by_document: dict[str, set[str]] = {}
    for document in documents:
        text = document.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Each document must contain non-empty text")
        document_id = str(document.get("document_id", ""))
        identity = str(document.get("chunk_id") or f"{document_id}\0{text}")
        stable_id = hashlib.sha256(identity.encode()).hexdigest()
        metadata = {
            key: value
            for key, value in document.items()
            if key != "text"
            and isinstance(value, (str, int, float, bool))
        }
        ids.append(stable_id)
        ids_by_document.setdefault(document_id, set()).add(stable_id)
        texts.append(text)
        metadatas.append(metadata)

    if texts:
        embeddings = generate_embeddings(texts, embedding_client)
        if len(embeddings) != len(texts):
            raise ValueError("Embedding provider returned an unexpected number of vectors")
        collection.upsert(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings,
        )

    for document_id in replace_document_ids or set():
        existing = collection.get(
            where={"document_id": document_id},
            include=["metadatas"],
        )
        stale_ids = set(existing.get("ids", [])) - ids_by_document.get(document_id, set())
        if stale_ids:
            collection.delete(ids=list(stale_ids))