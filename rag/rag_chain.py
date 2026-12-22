from config.vector_db_config import COLLECTION_NAME
from database.db_connection import get_client
from rag.response_generator import generate_response
from rag.source_citation import cited_sources, get_sources
from retrieval.retriever import retrieve
from retrieval.vector_store import get_collection


def answer_question(
    question: str,
    loan_type: str | None = None,
    embedding_client=None,
    language_model_client=None,
) -> dict:
    if not question.strip():
        raise ValueError("Question must not be empty")

    collection = get_collection(get_client(), COLLECTION_NAME)
    if collection.count() == 0:
        return {
            "answer": (
                "The loan knowledge base has no indexed documents yet. "
                "Please ask your administrator to load the approved loan references."
            ),
            "sources": [],
        }

    documents = retrieve(
        question,
        collection,
        loan_type=loan_type,
        embedding_client=embedding_client,
    )
    if not documents:
        return {
            "answer": (
                "I could not find a relevant approved reference for that question. "
                "Please check with a qualified relationship manager."
            ),
            "sources": [],
        }

    sources = get_sources(documents)
    response = generate_response(question, sources, client=language_model_client)
    return {"answer": response, "sources": cited_sources(response, sources)}