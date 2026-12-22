from openai import OpenAI

from config.llm_config import LLM_MODEL
from embedding.embedding_model import create_client
from rag.prompt_templates import build_message


def generate_response(
    question: str,
    sources: list[dict],
    client: OpenAI | None = None,
) -> str:
    client = client or create_client()
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=build_message(question, sources),
    )
    if not response.choices:
        raise RuntimeError("The language model returned no response choices")
    content = response.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError("The language model returned an empty response")
    return content.strip()