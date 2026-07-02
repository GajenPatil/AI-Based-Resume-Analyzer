from __future__ import annotations

from typing import List

from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text: str) -> List[str]:
    """Split long text into smaller chunks for the RAG pipeline."""
    splitter = RecursiveCharacterTextSplitter(
        separators=["\n", "\n\n"],
        chunk_size=1000,
        chunk_overlap=150,
        length_function=len,
    )
    return splitter.split_text(text)