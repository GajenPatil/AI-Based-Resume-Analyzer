import re
from typing import List


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def extract_keywords(text: str, limit: int = 12) -> List[str]:
    cleaned = normalize_text(text).lower()
    words = re.findall(r"[a-zA-Z\+#]{2,}", cleaned)
    stop_words = {
        "the",
        "and",
        "for",
        "with",
        "from",
        "that",
        "have",
        "this",
        "your",
        "will",
        "been",
        "into",
        "over",
        "were",
        "their",
        "about",
        "skills",
        "experience",
        "years",
        "work",
        "resume",
        "summary",
        "education",
        "project",
        "projects",
        "section",
        "certifications",
        "achievements",
    }
    filtered = [word for word in words if word.lower() not in stop_words]
    keywords = []
    for word in filtered:
        if word not in keywords:
            keywords.append(word)
    return keywords[:limit]
