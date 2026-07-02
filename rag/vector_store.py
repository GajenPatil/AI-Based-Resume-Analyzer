from __future__ import annotations

from typing import List

from langchain_community.vectorstores import FAISS


def create_vector_store(text_chunks: List[str], embeddings: object):
    """Create a FAISS vector store from text chunks."""
    return FAISS.from_texts(text_chunks, embedding=embeddings)

