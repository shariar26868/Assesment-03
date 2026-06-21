from pydantic import BaseModel, Field
from typing import Optional


class FilterParams(BaseModel):
    language:  Optional[str] = Field(None, description="ben | eng | mixed")
    doc_type:  Optional[str] = Field(None, description="form | article | general")
    date_from: Optional[str] = Field(None, description="YYYY-MM-DD")
    date_to:   Optional[str] = Field(None, description="YYYY-MM-DD")


class QueryRequest(BaseModel):
    query:   str = Field(..., description="Natural language question")
    filters: FilterParams = FilterParams()
    top_k:   int = Field(5, ge=1, le=20)


class SourceChunk(BaseModel):
    doc_id:      str
    filename:    str
    language:    str
    chunk_index: int
    similarity:  float
    text:        str


class RAGResponse(BaseModel):
    answer:  str
    sources: list[SourceChunk]
