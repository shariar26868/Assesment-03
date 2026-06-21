from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routers import ingest, search, documents
from app.db.chroma_client import init_chroma
from app.db.sqlite_client import init_db

app = FastAPI(
    title="Local OCR RAG System",
    description="Fully local Bangla+English document processing & RAG",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router,    prefix="/api/v1/ingest",    tags=["Ingest"])
app.include_router(search.router,    prefix="/api/v1/search",    tags=["Search"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])

@app.on_event("startup")
async def startup():
    init_db()
    init_chroma()

@app.get("/health")
def health():
    return {"status": "ok", "mode": "fully-local"}
