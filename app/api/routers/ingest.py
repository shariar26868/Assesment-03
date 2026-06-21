import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Form
from typing import Optional
from app.config import settings
from app.services.ingest_service import IngestService
from app.schemas.ingest_schema import IngestResponse

router = APIRouter()

ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg", "image/tiff"}

@router.post("/upload", response_model=IngestResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    language: str = Form("auto"),       # "ben" | "eng" | "auto"
    doc_type: str = Form("general"),    # "form" | "article" | "general"
    doc_date: Optional[str] = Form(None),  # "YYYY-MM-DD"
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")

    doc_id = str(uuid.uuid4())
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    save_path = upload_dir / f"{doc_id}_{file.filename}"

    async with aiofiles.open(save_path, "wb") as f:
        content = await file.read()
        await f.write(content)

    background_tasks.add_task(
        IngestService().process,
        doc_id=doc_id,
        file_path=str(save_path),
        filename=file.filename,
        language=language,
        doc_type=doc_type,
        doc_date=doc_date,
    )

    return IngestResponse(
        doc_id=doc_id,
        filename=file.filename,
        status="processing",
        message="Document queued for OCR and indexing",
    )
