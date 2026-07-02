from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List

try:
    from pypdf import PdfReader
except Exception:  # pragma: no cover - fallback for environments without pypdf
    PdfReader = None

try:
    from docx import Document as DocxDocument
except Exception:  # pragma: no cover - fallback for missing python-docx
    DocxDocument = None

SECTION_HEADERS = [
    "summary",
    "professional summary",
    "objective",
    "experience",
    "work experience",
    "education",
    "skills",
    "technical skills",
    "projects",
    "certifications",
    "achievements",
    "contact",
]


def extract_text_from_upload(uploaded_file: Any) -> str:
    """Extract text from a PDF, DOCX, or TXT upload object."""
    if uploaded_file is None:
        return ""

    if hasattr(uploaded_file, "getvalue"):
        content = uploaded_file.getvalue()
        filename = getattr(uploaded_file, "name", "resume")
    elif isinstance(uploaded_file, (str, Path)):
        file_path = Path(uploaded_file)
        if not file_path.exists():
            return ""
        content = file_path.read_bytes()
        filename = file_path.name
    else:
        return ""

    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        if PdfReader is None:
            return ""
        try:
            reader = PdfReader(BytesIO(content))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""

    if suffix == ".docx":
        if DocxDocument is None:
            return ""
        try:
            document = DocxDocument(BytesIO(content))
            return "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text)
        except Exception:
            return ""

    if suffix == ".txt":
        try:
            return content.decode("utf-8", errors="ignore")
        except Exception:
            return ""

    return ""


def parse_resume_sections(text: str) -> Dict[str, str]:
    """Parse resume text into section blocks by heading names."""
    normalized_text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in normalized_text.splitlines() if line.strip()]
    sections: Dict[str, List[str]] = {header: [] for header in SECTION_HEADERS}
    current_section = "summary"

    header_pattern = re.compile(r"^([A-Za-z ]+)[\:\-]*$", re.I)
    for line in lines:
        match = header_pattern.match(line)
        if match:
            header = match.group(1).strip().lower()
            if header in SECTION_HEADERS:
                current_section = header
                continue

        sections[current_section].append(line)

    return {header: "\n".join(lines).strip() for header, lines in sections.items()}


def extract_skills(text: str) -> List[str]:
    """Extract skill terms from a skills section or resume text."""
    if not text:
        return []

    cleaned = re.sub(r"[\r\n]+", "\n", text).strip()
    parts = re.split(r"[,;•\n]+", cleaned)
    skills = [part.strip() for part in parts if part.strip()]
    if len(skills) <= 3:
        fallback_terms = re.findall(
            r"\b(python|java|javascript|typescript|sql|excel|tableau|power bi|aws|azure|docker|kubernetes|react|angular|vue|machine learning|data analysis|project management|product management|marketing|sales|finance|accounting|ux|ui|design|devops|qa)\b",
            text,
            re.I,
        )
        for term in fallback_terms:
            normalized = term.strip()
            if normalized and normalized.lower() not in [s.lower() for s in skills]:
                skills.append(normalized)
    return skills[:30]


def is_resume_text(text: str) -> bool:
    """Detect whether a document looks like a resume based on headings and keywords."""
    if not text or len(text) < 300:
        return False

    normalized = text.lower()
    section_hits = sum(1 for header in SECTION_HEADERS if header in normalized)
    resume_keywords = ["experience", "education", "skills", "projects", "certifications", "summary", "objective"]
    keyword_hits = sum(1 for keyword in resume_keywords if keyword in normalized)
    year_matches = len(re.findall(r"\b(19|20)\d{2}\b", normalized))

    return (section_hits >= 2 and keyword_hits >= 2) or year_matches >= 2
