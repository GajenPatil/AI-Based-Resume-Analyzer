from __future__ import annotations

from typing import List

from rag.embeddings import get_embeddings
from rag.text_splitter import split_text
from rag.vector_store import create_vector_store


def build_rag_pipeline(documents: List[str]):
    """Build a simple retrieval pipeline from a list of documents."""
    chunks = []
    for document in documents:
        chunks.extend(split_text(document))

    embeddings = get_embeddings()
    vector_store = create_vector_store(chunks, embeddings)
    return {"chunks": chunks, "vector_store": vector_store}
