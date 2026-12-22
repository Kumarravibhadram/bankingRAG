import logging
from collections.abc import Callable
from uuid import uuid4

import chromadb
import streamlit as st
from openai import OpenAIError

from rag.rag_chain import answer_question
from rag.source_citation import CitationError

logger = logging.getLogger(__name__)


def initialize_chat_state() -> None:
    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []


def queue_question(question: str) -> None:
    st.session_state["pending_question"] = question


def clear_conversation() -> None:
    st.session_state["chat_messages"] = []
    st.session_state.pop("pending_question", None)


def _answer_prompt(question: str, loan_type: str | None) -> dict:
    try:
        with st.spinner("Searching approved loan references...", show_time=True):
            result = answer_question(question, loan_type=loan_type)
        return {
            "id": uuid4().hex,
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
        }
    except CitationError:
        logger.exception("Could not verify the answer citations")
        return {
            "id": uuid4().hex,
            "role": "assistant",
            "content": (
                "I could not produce an answer with valid source citations. "
                "Please try asking your question again."
            ),
            "sources": [],
            "error": True,
        }
    except (
        OpenAIError,
        chromadb.errors.ChromaError,
        OSError,
        RuntimeError,
        ValueError,
    ):
        logger.exception("Could not complete the knowledge chat request")
        return {
            "id": uuid4().hex,
            "role": "assistant",
            "content": (
                "I could not reach the knowledge service. Please check the "
                "service configuration and try again."
            ),
            "sources": [],
            "error": True,
        }


def _render_sources(sources: list[dict]) -> None:
    if not sources:
        return
    with st.expander(
        f"Sources used ({len(sources)})",
        icon=":material/library_books:",
    ):
        for source in sources:
            page = source.get("page")
            page_text = f" · page {page}" if page is not None else ""
            st.markdown(f"**{source['label']} · {source['title']}**")
            st.caption(f"{source['filename']}{page_text}")
            if source.get("text"):
                st.write(source["text"][:500])


def _render_messages(messages: list[dict]) -> None:
    for message in messages:
        avatar = (
            ":material/smart_toy:"
            if message["role"] == "assistant"
            else ":material/person:"
        )
        with st.chat_message(message["role"], avatar=avatar):
            if message.get("error"):
                st.error(
                    message["content"],
                    title="I couldn't complete that answer",
                )
            else:
                st.markdown(message["content"])
            if message["role"] == "assistant":
                _render_sources(message.get("sources", []))


def render_chat_interface(
    loan_type: str | None,
    render_welcome: Callable[[], None],
) -> None:
    initialize_chat_state()
    messages = st.session_state["chat_messages"]
    if messages:
        _render_messages(messages)
    else:
        render_welcome()

    prompt = st.chat_input(
        "Ask about loan options, eligibility, or required documents",
        key="knowledge_chat_input",
    )
    queued_question = st.session_state.pop("pending_question", None)
    prompt = prompt or queued_question
    if prompt:
        messages.append({"id": prompt, "role": "user", "content": prompt})
        messages.append(_answer_prompt(prompt, loan_type))
        st.rerun()