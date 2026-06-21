import pytest
from unittest.mock import patch, MagicMock
from app.core.ocr.ocr_factory import get_ocr_engine


def test_ocr_factory_returns_surya(monkeypatch):
    monkeypatch.setenv("DEFAULT_OCR_ENGINE", "surya")
    with patch("app.core.ocr.surya_ocr.extract_text") as mock:
        mock.return_value = "টেস্ট টেক্সট"
        fn = get_ocr_engine("ben")
        assert callable(fn)


def test_ocr_factory_returns_tesseract(monkeypatch):
    monkeypatch.setenv("DEFAULT_OCR_ENGINE", "tesseract")
    with patch("app.core.ocr.tesseract_ocr.extract_text") as mock:
        mock.return_value = "Test text"
        fn = get_ocr_engine("eng")
        assert callable(fn)
