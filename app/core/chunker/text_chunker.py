"""
Chunking Strategy:
  - RecursiveCharacterTextSplitter with Bangla-aware separators
  - Bangla sentence boundary: । (Dari/দাঁড়ি)
  - chunk_size=512, overlap=64 to preserve cross-chunk context
"""
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import settings

# Bangla uses । as sentence terminator (like English period)
BANGLA_SEPARATORS = ["\n\n", "\n", "।", ".", "!", "?", ";", " ", ""]
ENGLISH_SEPARATORS = ["\n\n", "\n", ".", "!", "?", ";", " ", ""]


def chunk_text(text: str, language: str = "auto") -> list[str]:
    """
    Split text into overlapping chunks.
    Uses Bangla-aware separators for ben/mixed/auto documents.
    """
    if language in ("ben", "mixed", "auto"):
        separators = BANGLA_SEPARATORS
    else:
        separators = ENGLISH_SEPARATORS

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=separators,
        length_function=len,
        is_separator_regex=False,
    )

    chunks = splitter.split_text(text)
    # Filter out empty or too-short chunks
    return [c.strip() for c in chunks if len(c.strip()) > 20]
