"""Tests for FastAPI endpoints (no LLM calls)."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app

client = TestClient(app)


class TestPageRoutes:
    def test_home_page(self):
        response = client.get("/")
        assert response.status_code == 200
        assert "EB-1A" in response.text

    def test_case_detail(self):
        response = client.get("/case/case-a-marwah")
        assert response.status_code == 200

    def test_case_not_found(self):
        response = client.get("/case/nonexistent")
        assert response.status_code == 404


class TestRetrieveEndpoint:
    def test_basic_retrieval(self):
        response = client.post("/api/retrieve", json={
            "query": "EB-1A awards",
            "n_results": 3,
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data["chunks"]) > 0
        assert len(data["chunks"]) <= 3
        assert data["total_chunks_in_index"] > 0

    def test_criterion_retrieval(self):
        response = client.post("/api/retrieve", json={
            "query": "awards for excellence",
            "criterion": "awards",
            "n_results": 3,
        })
        assert response.status_code == 200
        assert len(response.json()["chunks"]) > 0

    def test_formatted_context_included(self):
        response = client.post("/api/retrieve", json={
            "query": "Kazarian two-step test",
            "n_results": 2,
        })
        data = response.json()
        assert len(data["formatted_context"]) > 0
        assert "Source:" in data["formatted_context"]


class TestIndexStats:
    def test_returns_stats(self):
        response = client.get("/api/index-stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total_chunks"] > 0
        assert data["collection_name"] == "legal_docs"


class TestStatementEndpoints:
    def test_missing_statement_returns_404(self):
        response = client.get("/api/statement/nonexistent-case")
        assert response.status_code == 404


class TestOpenAPIDocs:
    def test_docs_available(self):
        response = client.get("/docs")
        assert response.status_code == 200

    def test_openapi_schema(self):
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "/api/retrieve" in schema["paths"]
        assert "/api/generate" in schema["paths"]
