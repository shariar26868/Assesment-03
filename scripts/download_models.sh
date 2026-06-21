#!/bin/bash
set -e
echo "==> Pulling Ollama model (llama3)..."
ollama pull llama3

echo "==> Pre-downloading MiniLM embedding model..."
python -c "
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L6-v2', cache_folder='models')
print('MiniLM ready!')
"

echo "==> Pre-downloading Surya OCR models..."
python -c "
from app.core.ocr.surya_ocr import _load_models
_load_models()
print('Surya ready!')
"

echo ""
echo "All models downloaded and ready!"
