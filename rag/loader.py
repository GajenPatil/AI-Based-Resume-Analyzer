from __future__ import annotations

from pathlib import Path
from typing import Any

from PyPDF2 import PdfReader


def load_pdf(file_path: Any) -> str:
    """Extract text from a PDF file path or uploaded file-like object."""
    if file_path is None:
        return ""

    try:
        if isinstance(file_path, (str, Path)):
            reader = PdfReader(str(file_path))
        else:
            reader = PdfReader(file_path)

        text_parts = []
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text_parts.append(content)
        return "\n".join(text_parts)
    except Exception:
        return ""