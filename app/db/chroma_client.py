import chromadb
from app.config import settings

_client = None
_collection = None


def init_chroma():
    global _client, _collection
    _client = chromadb.PersistentClient(path=settings.CHROMA_DIR)
    _collection = _client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def get_collection():
    if _collection is None:
        init_chroma()
    return _collection
