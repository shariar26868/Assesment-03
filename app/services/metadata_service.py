from typing import Optional
from app.db.sqlite_client import get_session
from app.db.models import Document
from sqlalchemy import and_


class MetadataService:
    def list_docs(
        self,
        language: Optional[str] = None,
        doc_type: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        limit: int = 20,
    ) -> list[Document]:
        with get_session() as session:
            query = session.query(Document)
            filters = []

            if language:
                filters.append(Document.language == language)
            if doc_type:
                filters.append(Document.doc_type == doc_type)
            if date_from:
                filters.append(Document.doc_date >= date_from)
            if date_to:
                filters.append(Document.doc_date <= date_to)

            if filters:
                query = query.filter(and_(*filters))

            docs = query.order_by(Document.created_at.desc()).limit(limit).all()
            session.expunge_all()
            return docs

    def get_doc(self, doc_id: str) -> Optional[Document]:
        with get_session() as session:
            doc = session.get(Document, doc_id)
            if doc:
                session.expunge(doc)
            return doc
