import os

from config import settings

API_KEY = settings.API_KEY
API_URL = settings.API_URL
RERANK_MODEL = settings.RERANK_MODEL
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-5.1")
