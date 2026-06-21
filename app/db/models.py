from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.sql import func
from app.db.sqlite_client import Base


class Document(Base):
    __tablename__ = "documents"

    id          = Column(String, primary_key=True, index=True)
    filename    = Column(String, nullable=False)
    language    = Column(String, default="auto")       # ben | eng | mixed
    doc_type    = Column(String, default="general")    # form | article | general
    doc_date    = Column(String, nullable=True)        # YYYY-MM-DD
    status      = Column(String, default="processing") # processing | ready | error
    chunk_count = Column(Integer, default=0)
    error_msg   = Column(String, nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Document id={self.id} filename={self.filename} lang={self.language}>"
