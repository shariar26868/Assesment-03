from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Local OCR RAG"
    DEBUG: bool = False

    UPLOAD_DIR: str = "uploads"
    PROCESSED_DIR: str = "processed"
    CHROMA_DIR: str = "chroma_db"
    MODEL_CACHE_DIR: str = "models"

    DEFAULT_OCR_ENGINE: str = "surya"   # "surya" | "tesseract"
    SUPPORTED_LANGS: list = ["ben", "eng"]

    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L6-v2"
    EMBEDDING_DEVICE: str = "cpu"

    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64

    CHROMA_COLLECTION: str = "documents"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    DATABASE_URL: str = "sqlite:///./local_rag.db"

    class Config:
        env_file = ".env"

settings = Settings()
