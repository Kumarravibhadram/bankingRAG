import logging

import chromadb
import streamlit as st
from openai import OpenAIError

from frontend.chat_interface import (
    clear_conversation,
    initialize_chat_state,
    queue_question,
    render_chat_interface,
)
from ingestion.indexer import sync_reference_documents
from ingestion.metadata_extractor import load_document_index

logger = logging.getLogger(__name__)

SAMPLE_QUESTIONS = (
    (
        "Home purchase",
        "What documents are needed for a home purchase loan?",
        "sample_home_purchase",
    ),
    (
        "Education",
        "How is eligibility assessed for an education loan?",
        "sample_education_loan",
    ),
)


def _load_catalog() -> list[dict[str, str]]:
    return load_document_index()


def _render_hero() -> None:
    st.html(
        """
        <style>
          .orbit-hero {
            align-items: center;
            background: radial-gradient(circle at 82% 30%, #43366b 0, #2c234b 38%, #261e43 100%);
            border: 1px solid #46386f;
            border-radius: 22px;
            box-sizing: border-box;
            color: #fff;
            display: grid;
            gap: 1rem;
            grid-template-columns: minmax(0, 1fr) 220px;
            min-height: 250px;
            overflow: hidden;
            padding: 2rem 2.1rem;
          }
          .orbit-copy { max-width: 540px; }
          .orbit-kicker {
            align-items: center;
            background: #49396e;
            border: 1px solid #64538a;
            border-radius: 999px;
            color: #e4d8ff;
            display: inline-flex;
            font-size: .72rem;
            font-weight: 700;
            gap: .4rem;
            letter-spacing: .08em;
            margin-bottom: .9rem;
            padding: .38rem .72rem;
            text-transform: uppercase;
          }
          .orbit-hero h1 {
            color: #fff;
            font-size: clamp(2.1rem, 4vw, 3rem);
            letter-spacing: -.045em;
            line-height: 1.02;
            margin: 0 0 .85rem;
          }
          .orbit-hero p {
            color: #d3cce4;
            font-size: .98rem;
            line-height: 1.55;
            margin: 0;
            max-width: 500px;
          }
          .orbit-art {
            align-items: center;
            display: flex;
            justify-content: center;
            min-width: 0;
          }
          .orbit-art svg { height: auto; max-width: 220px; width: 100%; }
          @media (max-width: 720px) {
            .orbit-hero { grid-template-columns: 1fr; padding: 1.4rem; }
            .orbit-art { display: none; }
          }
        </style>
        <section class="orbit-hero" aria-labelledby="orbit-title">
          <div class="orbit-copy">
            <span class="orbit-kicker">✦ Meet Orbit</span>
            <h1 id="orbit-title">Answers with<br>a paper trail.</h1>
            <p>Ask about loan products, eligibility, and process. Orbit searches approved banking references and shows you where each answer came from.</p>
          </div>
          <div class="orbit-art">
            <svg viewBox="0 0 260 220" role="img" aria-label="Orbit, a friendly banking knowledge assistant">
              <circle cx="132" cy="111" r="87" fill="#352a59" stroke="#7665a4" stroke-width="2"/>
              <path d="M56 151c15 21 41 35 73 35 46 0 84-32 89-72" fill="none" stroke="#81d5bd" stroke-width="2" opacity=".8"/>
              <path d="M128 35V20" stroke="#ffb99b" stroke-width="5" stroke-linecap="round"/>
              <circle cx="128" cy="14" r="8" fill="#ffb99b"/>
              <rect x="61" y="52" width="136" height="111" rx="38" fill="#b9a2ff"/>
              <rect x="73" y="63" width="112" height="82" rx="29" fill="#211a3a"/>
              <ellipse cx="106" cy="101" rx="8" ry="12" fill="#a5f0d7"/>
              <ellipse cx="153" cy="101" rx="8" ry="12" fill="#a5f0d7"/>
              <path d="M119 120c7 7 15 7 22 0" fill="none" stroke="#a5f0d7" stroke-width="4" stroke-linecap="round"/>
              <rect x="48" y="140" width="19" height="36" rx="10" transform="rotate(24 48 140)" fill="#a88df5"/>
              <rect x="188" y="140" width="19" height="36" rx="10" transform="rotate(-24 188 140)" fill="#a88df5"/>
              <path d="m128 143 5 10 11 2-8 8 2 11-10-5-10 5 2-11-8-8 11-2z" fill="#ffb98f"/>
              <path d="m224 57 5 11 11 4-11 4-5 11-4-11-11-4 11-4z" fill="#ffb98f"/>
              <circle cx="39" cy="82" r="4" fill="#9c87ff"/>
              <circle cx="215" cy="181" r="3" fill="#9c87ff"/>
              <circle cx="80" cy="197" r="3" fill="#9c87ff"/>
            </svg>
          </div>
        </section>
        """,
    )


def _render_welcome() -> None:
    _render_hero()
    st.markdown("#### Try a sample question")
    columns = st.columns(2, gap="medium")
    for column, (category, question, key) in zip(columns, SAMPLE_QUESTIONS):
        with column.container(border=True):
            st.badge(category, icon=":material/auto_awesome:", color="violet")
            st.write(question)
            st.button(
                "Ask Orbit",
                key=key,
                icon=":material/arrow_outward:",
                width="stretch",
                on_click=queue_question,
                args=(question,),
            )


def _render_source_panel(
    catalog: list[dict[str, str]],
    messages: list[dict],
) -> None:
    with st.container(border=True):
        st.markdown("### :material/layers: Knowledge sources")
        st.caption(
            "Orbit searches the loan knowledge base before answering, then lists the references used."
        )

        cited_sources = next(
            (
                message.get("sources", [])
                for message in reversed(messages)
                if message["role"] == "assistant"
            ),
            [],
        )
        if cited_sources:
            st.markdown("**Sources in the latest answer**")
            for source in cited_sources:
                with st.container(border=True):
                    st.caption(source["label"])
                    st.write(source["title"])
                    detail = source["filename"]
                    if source.get("page") is not None:
                        detail += f" · page {source['page']}"
                    st.caption(detail)
                    if source.get("text"):
                        st.write(source["text"][:240])
            return

        if messages:
            st.info(
                "No document citations were returned for the latest answer.",
                icon=":material/info:",
            )
        else:
            st.markdown("**In the catalog**")
            if not catalog:
                st.caption("No reference documents are listed yet.")
            for document in catalog[:4]:
                with st.container(border=True):
                    st.caption(
                        f"{document.get('format', 'Document')} · "
                        f"{document.get('loan_type', 'General')}"
                    )
                    st.write(
                        document.get("document_title")
                        or document.get("filename")
                        or "Untitled reference"
                    )
            st.caption(f"{len(catalog)} reference documents catalogued")

        st.markdown("**How Orbit works**")
        st.caption("01 · Search approved loan references")
        st.caption("02 · Draft a grounded answer")
        st.caption("03 · Show the source trail")


def main() -> None:
    st.set_page_config(
        page_title="Orbit · Banking knowledge chat",
        page_icon=":material/smart_toy:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    try:
        with st.spinner("Checking approved reference documents...", show_time=True):
            sync_reference_documents()
            catalog = _load_catalog()
    except (
        OpenAIError,
        chromadb.errors.ChromaError,
        FileNotFoundError,
        OSError,
        RuntimeError,
        ValueError,
    ):
        logger.exception("Could not automatically index the reference library")
        st.error(
            "Automatic indexing failed. Check the embedding service settings "
            "and reference documents, then reload the app to retry.",
            title="Could not index references",
        )
        st.stop()
    loan_types = sorted(
        {
            row["loan_type"]
            for row in catalog
            if row.get("loan_type")
        }
    )

    with st.sidebar:
        st.markdown("## :material/smart_toy: Orbit")
        st.caption("Banking knowledge assistant")
        st.button(
            "New conversation",
            key="new_conversation",
            icon=":material/add_comment:",
            width="stretch",
            on_click=clear_conversation,
        )
        loan_type = st.selectbox(
            "Filter by loan type",
            ["All loan types", *loan_types],
            key="loan_type_filter",
        )
        st.caption(f"{len(catalog)} documents in the reference catalog")
        st.caption(
            "References are indexed automatically. Indexing sends their text "
            "to the configured embedding service."
        )

    heading, mode = st.columns([4, 1], vertical_alignment="center")
    with heading:
        st.markdown("### Knowledge chat")
        st.caption("Banking product guide")
    with mode:
        st.badge("RAG mode", icon=":material/layers:", color="green")

    main_column, sources_column = st.columns([2.35, 1], gap="large")
    with main_column:
        render_chat_interface(
            loan_type=None if loan_type == "All loan types" else loan_type,
            render_welcome=_render_welcome,
        )
    with sources_column:
        initialize_chat_state()
        _render_source_panel(catalog, st.session_state["chat_messages"])