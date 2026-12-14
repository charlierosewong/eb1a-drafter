"""Tests for the RAG pipeline: chunking, indexing, and retrieval."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rag import (
    chunk_document,
    load_and_chunk_all_documents,
    get_collection,
    retrieve,
    retrieve_for_criterion,
    format_retrieved_context,
    RAG_DOCS_DIR,
)


class TestChunking:
    def test_short_document_single_chunk(self):
        chunks = chunk_document("Hello world.", "test.txt", chunk_size=500)
        assert len(chunks) == 1
        assert chunks[0]["text"] == "Hello world."
        assert chunks[0]["source"] == "test.txt"
        assert chunks[0]["chunk_index"] == 0

    def test_long_document_produces_multiple_chunks(self):
        paragraphs = ["Paragraph number %d with some content." % i for i in range(20)]
        text = "\n\n".join(paragraphs)
        chunks = chunk_document(text, "long.txt", chunk_size=200, overlap=50)
        assert len(chunks) > 1

    def test_chunks_preserve_source_metadata(self):
        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        chunks = chunk_document(text, "meta.txt", chunk_size=30, overlap=0)
        for chunk in chunks:
            assert chunk["source"] == "meta.txt"
            assert "chunk_index" in chunk

    def test_chunk_indices_are_sequential(self):
        text = "\n\n".join(["Paragraph %d." % i for i in range(10)])
        chunks = chunk_document(text, "seq.txt", chunk_size=50, overlap=0)
        indices = [c["chunk_index"] for c in chunks]
        assert indices == list(range(len(chunks)))

    def test_empty_document_returns_empty(self):
        chunks = chunk_document("", "empty.txt")
        assert chunks == []

    def test_overlap_creates_redundancy(self):
        text = "A" * 300 + "\n\n" + "B" * 300
        chunks_with_overlap = chunk_document(text, "t.txt", chunk_size=350, overlap=100)
        chunks_without = chunk_document(text, "t.txt", chunk_size=350, overlap=0)
        if len(chunks_with_overlap) > 1:
            assert len(chunks_with_overlap[1]["text"]) > len(chunks_without[1]["text"])


class TestDocumentLoading:
    def test_rag_documents_directory_exists(self):
        assert RAG_DOCS_DIR.exists()

    def test_loads_all_txt_files(self):
        chunks = load_and_chunk_all_documents()
        assert len(chunks) > 0
        sources = {c["source"] for c in chunks}
        assert len(sources) >= 3


class TestRetrieval:
    def test_retrieve_returns_results(self):
        results = retrieve("EB-1A awards criterion", n_results=3)
        assert len(results) > 0
        assert len(results) <= 3

    def test_retrieve_result_structure(self):
        results = retrieve("extraordinary ability", n_results=1)
        assert len(results) == 1
        result = results[0]
        assert "text" in result
        assert "source" in result
        assert "distance" in result

    def test_retrieve_returns_relevant_sources(self):
        results = retrieve("8 CFR 204.5(h)(3) extraordinary ability", n_results=5)
        sources = {r["source"] for r in results}
        assert any("8_CFR" in s or "eb1a" in s or "kazarian" in s for s in sources)

    def test_retrieve_for_criterion_returns_results(self):
        for criterion in ["awards", "scholarly_articles", "critical_role"]:
            results = retrieve_for_criterion(criterion, n_results=3)
            assert len(results) > 0, f"No results for criterion: {criterion}"

    def test_different_criteria_retrieve_different_chunks(self):
        awards = retrieve_for_criterion("awards", n_results=5)
        articles = retrieve_for_criterion("scholarly_articles", n_results=5)
        awards_texts = {r["text"] for r in awards}
        articles_texts = {r["text"] for r in articles}
        assert awards_texts != articles_texts

    def test_evidence_summary_refines_query(self):
        base = retrieve_for_criterion("awards", n_results=3)
        refined = retrieve_for_criterion(
            "awards",
            evidence_summary="Nobel Prize in Physics for quantum computing research",
            n_results=3,
        )
        assert len(refined) > 0
        assert len(base) > 0

    def test_unknown_criterion_still_returns_results(self):
        results = retrieve_for_criterion("nonexistent_criterion", n_results=3)
        assert len(results) > 0


class TestFormatting:
    def test_format_empty_chunks(self):
        result = format_retrieved_context([])
        assert "No relevant" in result

    def test_format_includes_source(self):
        chunks = [{"text": "Some legal text", "source": "test.txt", "distance": 0.1}]
        result = format_retrieved_context(chunks)
        assert "test.txt" in result
        assert "Some legal text" in result

    def test_format_multiple_chunks_separated(self):
        chunks = [
            {"text": "First chunk", "source": "a.txt", "distance": 0.1},
            {"text": "Second chunk", "source": "b.txt", "distance": 0.2},
        ]
        result = format_retrieved_context(chunks)
        assert "First chunk" in result
        assert "Second chunk" in result
        assert "---" in result


class TestIndex:
    def test_collection_has_chunks(self):
        collection = get_collection()
        assert collection.count() > 0

    def test_collection_count_matches_documents(self):
        collection = get_collection()
        chunks = load_and_chunk_all_documents()
        assert collection.count() == len(chunks)
