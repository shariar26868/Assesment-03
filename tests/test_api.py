import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_documents_empty():
    with patch("app.services.metadata_service.MetadataService.list_docs", return_value=[]):
        response = client.get("/api/v1/documents/list")
        assert response.status_code == 200
        assert response.json() == []


def test_list_documents_with_filter():
    with patch("app.services.metadata_service.MetadataService.list_docs", return_value=[]):
        response = client.get("/api/v1/documents/list?language=ben&doc_type=form")
        assert response.status_code == 200
