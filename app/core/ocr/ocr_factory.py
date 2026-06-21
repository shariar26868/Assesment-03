from app.config import settings


def get_ocr_engine(language: str = "auto"):
    """
    Returns the appropriate OCR extract_text function based on config.
    DEFAULT_OCR_ENGINE in .env controls which engine is used.
    """
    engine = settings.DEFAULT_OCR_ENGINE

    if engine == "surya":
        from app.core.ocr.surya_ocr import extract_text
    else:
        from app.core.ocr.tesseract_ocr import extract_text

    return extract_text
