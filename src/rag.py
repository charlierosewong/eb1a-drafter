"""
RAG pipeline for EB-1A regulatory document retrieval.
Chunks, embeds, and stores legal documents in ChromaDB.
Retrieves relevant context per criterion during statement generation.
"""

import os
import re
import logging
from pathlib import Path
from typing import List, Dict, Optional

import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)

RAG_DOCS_DIR = Path(__file__).parent.parent / "rag_documents"
CHROMA_DB_DIR = Path(__file__).parent.parent / "chroma_db"
COLLECTION_NAME = "legal_docs"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


def chunk_document(text: str, source: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[Dict]:
    """
    Split a document into overlapping chunks, preferring paragraph boundaries.

    Returns list of dicts with 'text', 'source', 'chunk_index' keys.
    """
    paragraphs = re.split(r'\n{2,}', text.strip())

    chunks = []
    current_chunk = ""
    current_start = 0

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if len(current_chunk) + len(para) + 1 <= chunk_size:
            current_chunk = (current_chunk + "\n\n" + para).strip()
        else:
            if current_chunk:
                chunks.append({
                    "text": current_chunk,
                    "source": source,
                    "chunk_index": len(chunks),
                })
            # Start new chunk with overlap from end of previous
            if current_chunk and overlap > 0:
                overlap_text = current_chunk[-overlap:]
                current_chunk = overlap_text + "\n\n" + para
            else:
                current_chunk = para

    if current_chunk.strip():
        chunks.append({
            "text": current_chunk,
            "source": source,
            "chunk_index": len(chunks),
        })

    return chunks


def load_and_chunk_all_documents() -> List[Dict]:
    """Load all documents from rag_documents/ and chunk them."""
    all_chunks = []

    if not RAG_DOCS_DIR.exists():
        logger.warning(f"RAG documents directory not found: {RAG_DOCS_DIR}")
        return all_chunks

    for file_path in sorted(RAG_DOCS_DIR.rglob("*.txt")):
        try:
            content = file_path.read_text()
            source = file_path.relative_to(RAG_DOCS_DIR).as_posix()
            chunks = chunk_document(content, source)
            all_chunks.extend(chunks)
            logger.info(f"  Chunked {source}: {len(chunks)} chunks")
        except Exception as e:
            logger.warning(f"  Failed to read {file_path}: {e}")

    logger.info(f"Total chunks: {len(all_chunks)}")
    return all_chunks


def get_collection() -> chromadb.Collection:
    """Get or create the ChromaDB collection."""
    client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def build_index(force: bool = False) -> int:
    """
    Index all RAG documents into ChromaDB.
    Returns the number of chunks indexed.
    """
    collection = get_collection()

    if collection.count() > 0 and not force:
        logger.info(f"Index already exists with {collection.count()} chunks. Use force=True to rebuild.")
        return collection.count()

    if collection.count() > 0:
        client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        client.delete_collection(COLLECTION_NAME)
        collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    logger.info("Building RAG index...")
    chunks = load_and_chunk_all_documents()

    if not chunks:
        logger.warning("No chunks to index.")
        return 0

    collection.add(
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"], "chunk_index": c["chunk_index"]} for c in chunks],
        ids=[f"chunk_{i}" for i in range(len(chunks))],
    )

    logger.info(f"Indexed {len(chunks)} chunks into ChromaDB.")
    return len(chunks)


def retrieve(query: str, n_results: int = 5) -> List[Dict]:
    """
    Retrieve the most relevant chunks for a query.

    Returns list of dicts with 'text', 'source', 'distance' keys.
    """
    collection = get_collection()

    if collection.count() == 0:
        logger.warning("RAG index is empty. Run build_index() first.")
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
    )

    retrieved = []
    for i in range(len(results["documents"][0])):
        retrieved.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "distance": results["distances"][0][i] if results.get("distances") else None,
        })

    return retrieved


def retrieve_for_criterion(criterion_name: str, evidence_summary: str = "", n_results: int = 5) -> List[Dict]:
    """
    Retrieve regulatory context relevant to a specific EB-1A criterion.

    Builds a targeted query combining the criterion name with optional
    evidence context to improve retrieval relevance.
    """
    criterion_queries = {
        "awards": "EB-1A criterion awards nationally internationally recognized prizes excellence in the field",
        "membership": "EB-1A criterion membership associations outstanding achievements members experts",
        "press": "EB-1A criterion published material about the alien professional major trade publications media",
        "judging": "EB-1A criterion judging participation as judge of others work in the field",
        "original_contributions": "EB-1A criterion original contributions major significance to the field",
        "scholarly_articles": "EB-1A criterion authorship scholarly articles professional journals publications",
        "exhibitions": "EB-1A criterion display work artistic exhibitions showcases",
        "critical_role": "EB-1A criterion leading critical role distinguished organizations",
        "high_salary": "EB-1A criterion high salary remuneration relative to others in field",
        "commercial_success": "EB-1A criterion commercial success performing arts",
    }

    base_query = criterion_queries.get(criterion_name, f"EB-1A {criterion_name} regulatory standard evidence requirements")

    if evidence_summary:
        query = f"{base_query} {evidence_summary[:200]}"
    else:
        query = base_query

    return retrieve(query, n_results=n_results)


def format_retrieved_context(chunks: List[Dict]) -> str:
    """Format retrieved chunks into a string for inclusion in a prompt."""
    if not chunks:
        return "No relevant regulatory context found."

    formatted = []
    for i, chunk in enumerate(chunks, 1):
        formatted.append(f"[Source: {chunk['source']}]\n{chunk['text']}")

    return "\n\n---\n\n".join(formatted)
