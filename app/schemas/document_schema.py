from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentOut(BaseModel):
    id:          str
    filename:    str
    language:    str
    doc_type:    str
    doc_date:    Optional[str]
    status:      str
    chunk_count: int
    created_at:  datetime

    model_config = {"from_attributes": True}
