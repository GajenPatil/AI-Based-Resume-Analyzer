"""
Centralized scoring logic for the resume analyzer.

This module owns every numeric score the app shows (overall match, experience
match, and the final weighted composite). Keeping the math in one place means
agents/resume_analyzer.py stays focused on orchestration instead of
duplicating scoring formulas.
"""
from __future__ import annotations

import re
from typing import Dict, List

from utils.helpers import extract_keywords

SENIORITY_TERMS = ["senior", "lead", "principal", "staff", "manager", "head"]
JUNIOR_TERMS = ["intern", "junior", "entry level", "associate", "trainee"]

# How much each pillar contributes to the final "Overall Match" score.
SCORE_WEIGHTS = {
    "keyword_match": 0.40,
    "skills_match": 0.30,
    "ats_score": 0.15,
    "experience_match": 0.15,
}


def keyword_match_score(resume_text: str, job_description: str) -> int:
    """Percentage of job-description keywords that also appear in the resume."""
    resume_keywords = set(extract_keywords(resume_text, limit=60))
    job_keywords = set(extract_keywords(job_description, limit=60))
    if not job_keywords:
        return 0
    overlap = len(resume_keywords & job_keywords)
    return min(100, max(0, round((overlap / len(job_keywords)) * 100)))


def experience_match_score(resume_text: str, job_description: str) -> int:
    """Heuristic estimate of seniority/experience alignment between resume and JD."""
    text = resume_text.lower()
    jd = job_description.lower()

    score = 50

    years_found = [int(y) for y in re.findall(r"(\d{1,2})\+?\s*(?:years|yrs)", text)]
    if years_found:
        score += min(25, max(years_found) * 3)
    elif "experience" in text:
        score += 10

    jd_wants_senior = any(term in jd for term in SENIORITY_TERMS)
    resume_is_senior = any(term in text for term in SENIORITY_TERMS)
    resume_is_junior = any(term in text for term in JUNIOR_TERMS)

    if jd_wants_senior and resume_is_senior:
        score += 15
    elif jd_wants_senior and resume_is_junior:
        score -= 15
    elif not jd_wants_senior and resume_is_junior:
        score += 5

    return min(100, max(0, score))


def composite_overall_score(
    resume_text: str,
    job_description: str,
    skills_match: int,
    ats_score: int,
) -> Dict[str, int]:
    """Blend every scoring pillar into one weighted 'Overall Match' number."""
    keyword_score = keyword_match_score(resume_text, job_description)
    experience_score = experience_match_score(resume_text, job_description)

    weighted = (
        keyword_score * SCORE_WEIGHTS["keyword_match"]
        + skills_match * SCORE_WEIGHTS["skills_match"]
        + ats_score * SCORE_WEIGHTS["ats_score"]
        + experience_score * SCORE_WEIGHTS["experience_match"]
    )

    return {
        "overall_score": min(100, max(0, round(weighted))),
        "keyword_score": keyword_score,
        "experience_match": experience_score,
    }


def score_band(score: int) -> str:
    """Human-readable label for a 0-100 score, used across the UI."""
    if score >= 85:
        return "Excellent Fit"
    if score >= 70:
        return "Strong Fit"
    if score >= 50:
        return "Moderate Fit"
    return "Needs Work"


def score_breakdown_table(
    overall_score: int, ats_score: int, skills_match: int, experience_match: int
) -> List[Dict[str, object]]:
    """Rows for a weighted-contribution table shown in the UI/PDF report."""
    return [
        {"metric": "Keyword Match", "weight": "40%", "score": overall_score},
        {"metric": "Skills Match", "weight": "30%", "score": skills_match},
        {"metric": "ATS Readiness", "weight": "15%", "score": ats_score},
        {"metric": "Experience Match", "weight": "15%", "score": experience_match},
    ]
