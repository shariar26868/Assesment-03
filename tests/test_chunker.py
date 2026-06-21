import pytest
from app.core.chunker.text_chunker import chunk_text


def test_chunk_english_text():
    text = "This is a test document. " * 50
    chunks = chunk_text(text, language="eng")
    assert len(chunks) > 0
    assert all(len(c) <= 600 for c in chunks)


def test_chunk_bangla_text():
    text = "এটি একটি পরীক্ষামূলক দলিল। " * 50
    chunks = chunk_text(text, language="ben")
    assert len(chunks) > 0


def test_chunk_filters_short_chunks():
    text = "Hi. " * 100
    chunks = chunk_text(text, language="eng")
    assert all(len(c) > 20 for c in chunks)


def test_chunk_mixed_text():
    text = ("This is English. এটি বাংলা। " * 30)
    chunks = chunk_text(text, language="mixed")
    assert len(chunks) > 0
