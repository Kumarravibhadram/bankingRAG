import chromadb

from config.settings import VECTOR_DIR


def get_client():
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(VECTOR_DIR))
