import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.rag_service import RAGService


@pytest.mark.asyncio
async def test_rag_returns_response_when_docs_found():
    service = RAGService()

    mock_results = {
        "documents": [["Some relevant context about floods."]],
        "metadatas": [[{
            "doc_id": "abc123",
            "filename": "test.pdf",
            "language": "eng",
            "chunk_index": 0,
        }]],
        "distances": [[0.15]],
    }

    with patch.object(service, '_build_where', return_value={}), \
         patch("app.services.rag_service.embed", return_value=[[0.1] * 384]), \
         patch("app.services.rag_service.get_collection") as mock_col, \
         patch("app.services.rag_service.generate_answer", new_callable=AsyncMock) as mock_llm:

        mock_col.return_value.query.return_value = mock_results
        mock_llm.return_value = "The answer is floods happened in 2024."

        response = await service.query("What happened?", {}, top_k=1)
        assert response.answer != ""
        assert len(response.sources) == 1


@pytest.mark.asyncio
async def test_rag_returns_no_results_message():
    service = RAGService()

    with patch("app.services.rag_service.embed", return_value=[[0.1] * 384]), \
         patch("app.services.rag_service.get_collection") as mock_col:

        mock_col.return_value.query.return_value = {
            "documents": [[]], "metadatas": [[]], "distances": [[]]
        }

        response = await service.query("Unknown query", {}, top_k=5)
        assert "No relevant" in response.answer or "পাওয়া যায়নি" in response.answer


def test_build_where_single_filter():
    service = RAGService()
    result = service._build_where({"language": "ben"})
    assert result == {"language": {"$eq": "ben"}}


def test_build_where_multiple_filters():
    service = RAGService()
    result = service._build_where({"language": "ben", "doc_type": "form"})
    assert "$and" in result
    assert len(result["$and"]) == 2


def test_build_where_empty():
    service = RAGService()
    result = service._build_where({})
    assert result == {}
