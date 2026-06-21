"""
Local Multilingual Embedding Model.
Model: paraphrase-multilingual-MiniLM-L6-v2
  - Supports 50+ languages including Bangla
  - Runs 100% locally — zero API calls
  - ~420MB model size
  - 384-dimensional vectors
"""
from sentence_transformers import SentenceTransformer
from app.config import settings

_model: SentenceTransformer = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(
            settings.EMBEDDING_MODEL,
            device=settings.EMBEDDING_DEVICE,
            cache_folder=settings.MODEL_CACHE_DIR,
        )
    return _model


def embed(texts: list[str]) -> list[list[float]]:
    """Embed a list of texts. Returns list of float vectors."""
    if not texts:
        return []
    model = get_model()
    vectors = model.encode(
        texts,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return vectors.tolist()
