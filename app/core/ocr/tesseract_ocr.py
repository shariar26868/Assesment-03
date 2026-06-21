"""
Tesseract OCR — Fallback engine.

Trade-offs:
  + Lightweight, fast, well-tested
  + Easy to install (apt-get)
  - Lower accuracy on complex Bangla conjunct consonants
  - Struggles with handwritten or low-quality scans
"""
import pytesseract
from PIL import Image

LANG_MAP = {
    "ben":   "ben",
    "eng":   "eng",
    "auto":  "ben+eng",
    "mixed": "ben+eng",
}


def extract_text(image_path: str, language: str = "auto") -> str:
    """
    Run Tesseract OCR on an image file. Returns extracted text.
    Requires: tesseract-ocr + tesseract-ocr-ben installed on system.
    """
    lang = LANG_MAP.get(language, "ben+eng")
    image = Image.open(image_path)
    config = r"--oem 3 --psm 3"
    text = pytesseract.image_to_string(image, lang=lang, config=config)
    return text.strip()
