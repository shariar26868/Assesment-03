"""
Hybrid RAG Pipeline:
  1. Embed the query locally (MiniLM — no API)
  2. Apply strict metadata WHERE filters in ChromaDB
  3. Retrieve top_k chunks by cosine similarity
  4. Feed context + query to local Ollama LLM
  5. Return answer + source chunks

Manual metadata filtering works by building a ChromaDB `where` clause
from user-supplied filters BEFORE the vector search. This means only
documents matching ALL filters are candidates for similarity ranking.
"""
from app.core.embeddings.embedding_model import embed
from app.core.llm.ollama_client import generate_answer
from app.db.chroma_client import get_collection
from app.schemas.search_schema import RAGResponse, SourceChunk


class RAGService:
    async def query(
        self,
        query: str,
        filters: dict,
        top_k: int = 5,
    ) -> RAGResponse:
        # 1. Embed the user query locally
        query_vector = embed([query])[0]

        # 2. Build ChromaDB where clause from manual filters
        where = self._build_where(filters)

        # 3. Vector similarity search (with optional metadata pre-filter)
        collection = get_collection()
        search_kwargs = dict(
            query_embeddings=[query_vector],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        if where:
            search_kwargs["where"] = where

        results = collection.query(**search_kwargs)

        chunks = results["documents"][0]
        metas  = results["metadatas"][0]
        dists  = results["distances"][0]

        if not chunks:
            return RAGResponse(
                answer="কোনো প্রাসঙ্গিক তথ্য পাওয়া যায়নি। / No relevant documents found.",
                sources=[],
            )

        # 4. Build context string
        context = "\n\n---\n\n".join(chunks)

        # 5. Generate answer via local LLM (Ollama)
        answer = await generate_answer(context, query)

        # 6. Build source references
        sources = [
            SourceChunk(
                doc_id=m["doc_id"],
                filename=m["filename"],
                language=m["language"],
                chunk_index=m["chunk_index"],
                similarity=round(1 - d, 4),
                text=c[:300] + ("..." if len(c) > 300 else ""),
            )
            for c, m, d in zip(chunks, metas, dists)
        ]

        return RAGResponse(answer=answer, sources=sources)

    def _build_where(self, filters: dict) -> dict:
        """
        Convert user filter dict → ChromaDB where clause.

        Single filter  → {"language": {"$eq": "ben"}}
        Multiple filters → {"$and": [{...}, {...}]}
        """
        conditions = []

        if filters.get("language"):
            conditions.append({"language": {"$eq": filters["language"]}})

        if filters.get("doc_type"):
            conditions.append({"doc_type": {"$eq": filters["doc_type"]}})

        if filters.get("date_from"):
            conditions.append({"doc_date": {"$gte": filters["date_from"]}})

        if filters.get("date_to"):
            conditions.append({"doc_date": {"$lte": filters["date_to"]}})

        if len(conditions) == 0:
            return {}
        if len(conditions) == 1:
            return conditions[0]
        return {"$and": conditions}
