# Local OCR & Dynamic RAG System

Fully local Bangla + English document processing and RAG pipeline.  
**No external API calls. Everything runs on your machine.**

## Stack
| Component | Tool |
|---|---|
| OCR (primary) | Surya OCR — best for Bangla |
| OCR (fallback) | Tesseract + `ben` language pack |
| Embeddings | `paraphrase-multilingual-MiniLM-L6-v2` |
| Vector DB | ChromaDB (persistent, local) |
| Metadata DB | SQLite via SQLAlchemy |
| LLM | Ollama (llama3 / mistral) |
| API | FastAPI |

## Quick Start

### System Requirements
- **Python**: 3.10+
- **RAM**: 8GB minimum (16GB+ recommended for OCR + embeddings)
- **Disk**: 5GB+ for models
- **OS**: Linux, macOS, or Windows (with WSL2 recommended)

### Windows Setup

#### 1. Clone & Create Virtual Environment
```powershell
git clone https://github.com/your-repo/local-ocr-rag
cd local-ocr-rag
python -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

#### 2. Install Tesseract OCR
- Download installer: https://github.com/UB-Mannheim/tesseract/wiki
- Install `tesseract-ocr-w64-setup-v5.x.exe`
- During installation, select **Bangla** language in addition to English
- Add to PATH (or set in `.env`):
```
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

#### 3. Install Ollama
- Download: https://ollama.ai/download
- Install and run the installer
- Start Ollama (it runs as a background service)
- Pull a model:
```powershell
ollama pull llama3
```

#### 4. Setup Environment
```powershell
cp .env.example .env
```
Edit `.env` if needed (Tesseract path, Ollama endpoint, etc.)

#### 5. Download Models (first run only)
```bash
bash scripts/download_models.sh
```
This downloads:
- Surya OCR models (~1GB)
- MiniLM embeddings (~500MB)

#### 6. Run Server
```powershell
uvicorn app.main:app --reload --port 8000
```
Server runs at: **http://localhost:8000**

---

### Linux/macOS Setup

#### 1. Clone & Create Virtual Environment
```bash
git clone https://github.com/your-repo/local-ocr-rag
cd local-ocr-rag
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

#### 2. Install Tesseract OCR
**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-ben
```

**macOS:**
```bash
brew install tesseract tesseract-lang
```

#### 3. Install Ollama
**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3
```

**macOS:**
```bash
brew install ollama
ollama pull llama3
```

#### 4. Setup & Run
```bash
cp .env.example .env
bash scripts/download_models.sh
uvicorn app.main:app --reload --port 8000
```

## Docker

```bash
docker compose -f docker/docker-compose.yml up --build
```

## API Endpoints - Complete Reference

### 1. Health Check
**GET** `/health`

No authentication required.

**Response (200 OK):**
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

---

### 2. Upload Document
**POST** `/api/v1/ingest/upload`

Upload PDF, image, or document for OCR and indexing.

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/ingest/upload \
  -F "file=@resume.pdf" \
  -F "language=ben" \
  -F "doc_type=resume" \
  -F "doc_date=2024-06-01"
```

**Form Parameters:**
| Parameter | Type | Required | Description |
|---|---|---|---|
| `file` | File | ✓ | PDF, PNG, JPG, TIFF |
| `language` | String | ✓ | `ben` (Bangla) or `eng` (English) |
| `doc_type` | String | ✗ | e.g., `article`, `form`, `resume`, `invoice` |
| `doc_date` | String | ✗ | ISO format: `YYYY-MM-DD` |

**Response (200 OK):**
```json
{
  "document_id": "d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20",
  "filename": "resume.pdf",
  "pages": 2,
  "chunks": 8,
  "status": "indexed",
  "message": "Document successfully uploaded and indexed"
}
```

**Response (400 Bad Request):**
```json
{
  "detail": "File type not supported. Use PDF, PNG, JPG, or TIFF"
}
```

---

### 3. Search with RAG Query
**POST** `/api/v1/search/query`

Query documents with filters and get LLM-generated answers.

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/search/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "বন্যার ক্ষতিপূরণ কীভাবে পাব?",
    "language": "ben",
    "filters": {
      "doc_type": "form",
      "date_from": "2024-01-01"
    },
    "top_k": 5
  }'
```

**JSON Body:**
| Field | Type | Required | Description |
|---|---|---|---|
| `query` | String | ✓ | Search query in Bangla or English |
| `language` | String | ✓ | `ben` or `eng` |
| `filters` | Object | ✗ | Optional filtering |
| `top_k` | Integer | ✗ | Number of results (default: 5) |

**Response (200 OK):**
```json
{
  "query": "বন্যার ক্ষতিপূরণ কীভাবে পাব?",
  "answer": "বন্যার ক্ষতিপূরণের জন্য আপনি স্থানীয় প্রশাসনে আবেদন করতে পারেন। প্রয়োজনীয় ডকুমেন্ট হল: ক্ষতির প্রমাণ, আইডি কার্ড এবং ব্যাংক অ্যাকাউন্টের তথ্য।",
  "context": [
    {
      "chunk_id": "c1a2f3b4-11ef-b87e-c42c03b93c20",
      "document_id": "d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20",
      "text": "আবেদনকারীকে স্থানীয় জেলা প্রশাসকের অফিসে আবেদন জমা দিতে হবে...",
      "similarity_score": 0.92,
      "doc_type": "form",
      "doc_date": "2024-01-15"
    },
    {
      "chunk_id": "c2b3e4c5-11ef-b87e-c42c03b93c20",
      "document_id": "d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20",
      "text": "প্রয়োজনীয় ডকুমেন্ট: জাতীয় পরিচয়পত্র, ক্ষতির ফটোগ্রাফ...",
      "similarity_score": 0.88,
      "doc_type": "form",
      "doc_date": "2024-01-15"
    }
  ],
  "retrieved_chunks": 2
}
```

---

### 4. List All Documents
**GET** `/api/v1/documents/list`

Get all uploaded and indexed documents.

**Response (200 OK):**
```json
{
  "documents": [
    {
      "id": "d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20",
      "filename": "resume.pdf",
      "language": "ben",
      "doc_type": "resume",
      "doc_date": "2024-06-01",
      "pages": 2,
      "chunks": 8,
      "uploaded_at": "2024-06-21T10:30:00Z",
      "status": "indexed"
    },
    {
      "id": "e8b9c4d3-5d0f-12eg-c98f-d53d04c04d31",
      "filename": "form_2024.pdf",
      "language": "ben",
      "doc_type": "form",
      "doc_date": "2024-01-15",
      "pages": 5,
      "chunks": 20,
      "uploaded_at": "2024-06-20T14:45:00Z",
      "status": "indexed"
    }
  ],
  "total": 2
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/documents/list
```

---

### 5. Get Single Document
**GET** `/api/v1/documents/{id}`

Retrieve detailed metadata and chunks for a specific document.

**Parameters:**
| Parameter | Type | Required | Description |
|---|---|---|---|
| `id` | String | ✓ | Document UUID |

**Response (200 OK):**
```json
{
  "id": "d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20",
  "filename": "resume.pdf",
  "language": "ben",
  "doc_type": "resume",
  "doc_date": "2024-06-01",
  "pages": 2,
  "total_chunks": 8,
  "chunks": [
    {
      "chunk_id": "c1a2f3b4-11ef-b87e-c42c03b93c20",
      "text": "আমার নাম রহিম আহমেদ। আমি একজন সফটওয়্যার ইঞ্জিনিয়ার...",
      "page": 1
    },
    {
      "chunk_id": "c2b3e4c5-11ef-b87e-c42c03b93c20",
      "text": "আমার দক্ষতা: Python, JavaScript, React, FastAPI...",
      "page": 1
    }
  ]
}
```

**Example:**
```bash
curl http://localhost:8000/api/v1/documents/d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20
```

**Response (404 Not Found):**
```json
{
  "detail": "Document not found"
}
```

---

### 6. Delete Document
**DELETE** `/api/v1/documents/{id}`

Remove document from vector DB and metadata DB.

**Response (200 OK):**
```json
{
  "message": "Document deleted successfully",
  "document_id": "d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20"
}
```

**Example:**
```bash
curl -X DELETE http://localhost:8000/api/v1/documents/d7a8f3b2-4c9e-11ef-b87e-c42c03b93c20
```

---

## Workflow Example

```bash
# 1. Check server health
curl http://localhost:8000/health

# 2. Upload a Bengali document
curl -X POST http://localhost:8000/api/v1/ingest/upload \
  -F "file=@bangla_article.pdf" \
  -F "language=ben" \
  -F "doc_type=article" \
  -F "doc_date=2024-06-01"
# Response includes: document_id

# 3. List documents
curl http://localhost:8000/api/v1/documents/list

# 4. Search with RAG
curl -X POST http://localhost:8000/api/v1/search/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "এই নিবন্ধটির মূল বিষয় কী?",
    "language": "ben",
    "top_k": 3
  }'

# 5. Get document details
curl http://localhost:8000/api/v1/documents/{document_id}

# 6. Delete when done
curl -X DELETE http://localhost:8000/api/v1/documents/{document_id}
```

## Run Tests

```bash
pytest tests/ -v
```

**Test Files:**
- `test_ocr.py` — Surya & Tesseract OCR
- `test_chunker.py` — Text chunking & embedding
- `test_api.py` — API endpoint tests
- `test_rag.py` — RAG pipeline tests

---

## Docker Deployment

```bash
docker compose -f docker/docker-compose.yml up --build
```

This builds and runs:
- FastAPI server (port 8000)
- Ollama service (port 11434)
- ChromaDB persistent store
- SQLite metadata DB

---

## Troubleshooting

### Issue: `ollama: command not found`
- **Solution**: Ollama not installed or not in PATH. Download from https://ollama.ai and install properly.

### Issue: `ImportError: cannot import name 'PreTrainedModel'`
- **Solution**: Dependency mismatch. Run: `pip install --upgrade -r requirements.txt`

### Issue: Tesseract OCR not found
- **Windows**: Install from https://github.com/UB-Mannheim/tesseract/wiki
- **Linux**: `sudo apt install tesseract-ocr tesseract-ocr-ben`
- **macOS**: `brew install tesseract tesseract-lang`
- Set `TESSERACT_PATH` in `.env` if not in PATH

### Issue: "CUDA out of memory" errors
- **Solution**: Reduce batch size in `.env` or close other GPU apps
- Use CPU for embeddings: set `DEVICE=cpu` in `.env`

### Issue: Slow first query
- **Solution**: Normal! First run downloads Surya models (~1GB) and caches embeddings. Subsequent queries are fast.

### Issue: Vector store not persisting
- **Solution**: Check `chroma_db/` folder permissions. ChromaDB stores data locally in this folder.

---

## Project Structure

```
app/
├── main.py                 # FastAPI app initialization
├── config.py               # Configuration & environment
├── api/
│   ├── routers/            # API endpoint handlers
│   │   ├── ingest.py       # Upload & indexing
│   │   ├── search.py       # RAG search
│   │   └── documents.py    # Document management
│   ├── dependencies.py     # Dependency injection
│   └── schemas/            # Pydantic models
├── core/
│   ├── ocr/                # OCR engines (Surya, Tesseract)
│   ├── embeddings/         # Sentence-transformers
│   ├── chunker/            # Text chunking logic
│   └── llm/                # Ollama client
├── services/
│   ├── ingest_service.py   # Document processing pipeline
│   ├── rag_service.py      # RAG query pipeline
│   └── metadata_service.py # Metadata DB operations
└── db/
    ├── chroma_client.py    # Vector store interface
    ├── sqlite_client.py    # Metadata DB interface
    └── models.py           # SQLAlchemy ORM models
```

---

## Environment Variables (`.env`)

```env
# Server
ENVIRONMENT=development
PORT=8000

# OCR
OCR_ENGINE=surya  # or tesseract
TESSERACT_PATH=/usr/bin/tesseract  # Windows: C:\Program Files\Tesseract-OCR\tesseract.exe
LANGUAGE=ben

# Embeddings
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L6-v2
DEVICE=cuda  # or cpu

# LLM
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3

# Vector DB
CHROMA_DB_PATH=./chroma_db

# SQLite
SQLITE_DB_PATH=./chroma_db/metadata.db
```

---

## Performance Tips

1. **Pre-download models**: Run `bash scripts/download_models.sh` once to avoid slow first query
2. **Use GPU**: Set `DEVICE=cuda` in `.env` if GPU available
3. **Batch uploads**: Process multiple documents together
4. **Adjust chunking**: Edit `app/core/chunker/text_chunker.py` for better RAG recall

---

## License

MIT
