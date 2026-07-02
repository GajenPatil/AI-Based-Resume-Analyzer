from __future__ import annotations

from langchain_community.embeddings import HuggingFaceEmbeddings


def get_embeddings():
    """Create sentence-transformer embeddings for the RAG pipeline."""
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")