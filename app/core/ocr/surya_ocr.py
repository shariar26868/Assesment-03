"""
Surya OCR — Primary engine for Bangla + English.
Fully local, no API calls. Best for complex Bangla conjunct consonants (যুক্তাক্ষর).

Trade-offs:
  + High accuracy on Bangla script
  + Handles mixed Bangla-English documents
  - Heavier model (~2GB), slower on CPU
  - First run downloads model weights automatically
"""
from PIL import Image

_det_processor = None
_det_model = None
_rec_model = None
_rec_processor = None


def _load_models():
    global _det_processor, _det_model, _rec_model, _rec_processor
    if _det_model is None:
        try:
            from surya.model.detection.model import load_model as load_det_model
            from surya.model.recognition.model import load_model as load_rec_model
            from surya.model.detection.processor import load_processor as load_det_processor
            from surya.model.recognition.processor import load_processor as load_rec_processor

            _det_processor = load_det_processor()
            _det_model     = load_det_model()
            _rec_model     = load_rec_model()
            _rec_processor = load_rec_processor()
        except ImportError:
            raise ImportError("surya-ocr not installed. Run: pip install surya-ocr")


def extract_text(image_path: str, language: str = "auto") -> str:
    """
    Run Surya OCR on an image file. Returns extracted text.
    language: "ben" | "eng" | "auto" (auto = tries both)
    """
    from surya.ocr import run_ocr

    _load_models()

    lang_map = {
        "ben":  ["bn"],
        "eng":  ["en"],
        "auto": ["bn", "en"],
        "mixed": ["bn", "en"],
    }
    langs = lang_map.get(language, ["bn", "en"])

    image = Image.open(image_path).convert("RGB")
    predictions = run_ocr(
        [image],
        [langs],
        _det_model,
        _det_processor,
        _rec_model,
        _rec_processor,
    )

    lines = []
    for page in predictions:
        for line in page.text_lines:
            if line.text.strip():
                lines.append(line.text)

    return "\n".join(lines)
