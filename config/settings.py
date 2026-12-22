import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"
INDEX_PATH = DATA_DIR / "raw" / "csv" / "loan_document_index.csv"
VECTOR_DIR = DATA_DIR / "vectorstore" / "chromadb"
DATADIR = DATA_DIR
INDEXDIR = INDEX_PATH

EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
DATABASE_URL = os.getenv("DATABASE_URL")
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY")
API_URL = os.getenv("OPENAI_BASE_URL") or os.getenv("API_URL")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
CHUNKING_STRATEGY = os.getenv("CHUNKING_STRATEGY", "recursive").lower()
SEARCH_K = int(os.getenv("SEARCH_K", "5"))
SEARCH_STRATEGY = os.getenv("SEARCH_STRATEGY", "similarity").lower()
RERANK_MODEL = os.getenv("RERANK_MODEL")
