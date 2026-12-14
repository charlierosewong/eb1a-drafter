"""
One-time script to index RAG documents into ChromaDB.
Run this before starting the app:  python src/build_index.py
"""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from rag import build_index, get_collection, RAG_DOCS_DIR

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


def main():
    logger.info("=" * 50)
    logger.info("Building RAG index")
    logger.info("=" * 50)

    doc_count = len(list(RAG_DOCS_DIR.rglob("*.txt")))
    logger.info(f"\nDocuments directory: {RAG_DOCS_DIR}")
    logger.info(f"Documents found: {doc_count}")

    if doc_count == 0:
        logger.error("No .txt files found in rag_documents/. Add documents and re-run.")
        sys.exit(1)

    chunk_count = build_index(force=True)

    logger.info(f"\nIndex built successfully.")
    logger.info(f"  Chunks indexed: {chunk_count}")
    logger.info(f"  Storage: ./chroma_db/")

    collection = get_collection()
    logger.info(f"  Collection count: {collection.count()}")

    logger.info("\nTest query: 'EB-1A awards criterion'")
    results = collection.query(query_texts=["EB-1A awards criterion"], n_results=3)
    for i, doc in enumerate(results["documents"][0]):
        source = results["metadatas"][0][i]["source"]
        logger.info(f"  [{i+1}] {source}: {doc[:100]}...")

    logger.info("\nDone. You can now start the app.")


if __name__ == "__main__":
    main()
