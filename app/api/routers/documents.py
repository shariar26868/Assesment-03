from fastapi import APIRouter, Query
from typing import Optional
from app.services.metadata_service import MetadataService
from app.schemas.document_schema import DocumentOut

router = APIRouter()

@router.get("/list", response_model=list[DocumentOut])
def list_documents(
    language:  Optional[str] = Query(None, description="ben | eng | mixed"),
    doc_type:  Optional[str] = Query(None, description="form | article | general"),
    date_from: Optional[str] = Query(None, description="YYYY-MM-DD"),
    date_to:   Optional[str] = Query(None, description="YYYY-MM-DD"),
    limit: int = Query(20, le=100),
):
    return MetadataService().list_docs(
        language=language,
        doc_type=doc_type,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
    )

@router.get("/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: str):
    doc = MetadataService().get_doc(doc_id)
    if not doc:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Document not found")
    return doc
