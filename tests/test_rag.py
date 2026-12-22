import pytest

from rag import rag_chain
from rag.prompt_templates import build_message
from rag.source_citation import CitationError, label_sources


def test_answer_keeps_only_sources_cited_inline(monkeypatch):
    documents = [
        {"id": "1", "text": "First", "metadata": {"filename": "one.pdf", "page": 2}},
        {"id": "2", "text": "Second", "metadata": {"filename": "two.docx", "page": -1}},
    ]

    class Collection:
        def count(self):
            return 2

    monkeypatch.setattr(rag_chain, "get_client", lambda: object())
    monkeypatch.setattr(rag_chain, "get_collection", lambda client, name: Collection())
    monkeypatch.setattr(rag_chain, "retrieve", lambda *args, **kwargs: documents)
    monkeypatch.setattr(
        rag_chain,
        "generate_response",
        lambda *args, **kwargs: "An answer supported by the second guide. [Source 2]",
    )

    result = rag_chain.answer_question("Question?")

    assert result["answer"].endswith("[Source 2]")
    assert [source["label"] for source in result["sources"]] == ["Source 2"]
    assert result["sources"][0]["page"] is None
    assert "[Source 1]" in build_message("Question?", label_sources(documents))[0]["content"]


@pytest.mark.parametrize("answer", ["An uncited answer.", "Wrong source. [Source 99]"])
def test_answer_rejects_missing_or_unknown_citations(monkeypatch, answer):
    class Collection:
        def count(self):
            return 1

    monkeypatch.setattr(rag_chain, "get_client", lambda: object())
    monkeypatch.setattr(rag_chain, "get_collection", lambda client, name: Collection())
    monkeypatch.setattr(
        rag_chain, "retrieve", lambda *args, **kwargs: [{"id": "1", "text": "Reference"}]
    )
    monkeypatch.setattr(rag_chain, "generate_response", lambda *args, **kwargs: answer)

    with pytest.raises(CitationError):
        rag_chain.answer_question("Question?")