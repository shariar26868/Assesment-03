from fastapi import APIRouter
from app.services.rag_service import RAGService
from app.schemas.search_schema import QueryRequest, RAGResponse

router = APIRouter()

@router.post("/query", response_model=RAGResponse)
async def query_documents(request: QueryRequest):
    """
    Natural language query with optional metadata filters.
    Supports: language, doc_type, date_from, date_to
    """
    result = await RAGService().query(
        query=request.query,
        filters=request.filters.model_dump(exclude_none=True),
        top_k=request.top_k,
    )
    return result
