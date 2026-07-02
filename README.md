# AI Resume Analyzer

A multi-agent Streamlit app that scores a resume against a job description —
ATS compatibility, skill match, weighted overall fit, tailored interview
questions, and a downloadable PDF report.

## Features
- Upload resume in PDF, DOCX, or TXT format
- Paste or use a sample job description
- Weighted **Overall Match** score (keywords 40% / skills 30% / ATS 15% / experience 15%)
- Interactive gauge + bar charts for every score
- ATS compatibility report with pass/fail checks and fix-it recommendations
- Skill-gap analysis (matched vs. missing skills)
- AI-generated interview questions, improvement areas, and suggested job titles
- One-click **PDF report export**
- Optional Groq LLM enrichment — the app works fully offline without an API key

## Project Structure
```
app.py                        Streamlit UI (dashboard, charts, PDF export button)
agents/
  resume_analyzer.py          Orchestrates all agents into one result
  ats_checker.py               Agent: ATS compatibility scoring
  skills_matcher.py             Agent: keyword + LLM-enhanced skill matching
  interview_questions.py       Agent: tailored interview question generation
llm/
  model.py                     Groq LLM connection (returns None if no API key)
  prompts.py                   Prompt templates for the LLM agents
utils/
  parser.py                    PDF/DOCX/TXT text extraction + section parsing
  helpers.py                   Keyword extraction utilities
  scoring.py                   Weighted scoring engine (single source of truth for all scores)
  report.py                    PDF report generation (reportlab)
rag/                           Lightweight retrieval scaffolding for future extensions
```

## Run Locally
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # optional: add GROQ_API_KEY for LLM-enhanced results
streamlit run app.py
```

## How scoring works
`utils/scoring.py` blends four pillars into the headline **Overall Match** score:

| Pillar             | Weight | Source                                  |
|---------------------|--------|------------------------------------------|
| Keyword Match        | 40%    | Resume/JD keyword overlap                |
| Skills Match          | 30%    | `agents/skills_matcher.py`               |
| ATS Readiness          | 15%    | `agents/ats_checker.py`                  |
| Experience Match        | 15%    | Seniority + years-of-experience heuristics |

## Notes
- Without a `GROQ_API_KEY`, every score and recommendation still works — the
  app falls back to deterministic keyword/heuristic scoring in `utils/scoring.py`,
  `agents/skills_matcher.py`, and `agents/interview_questions.py`.
- With a `GROQ_API_KEY`, the resume analyzer layers LLM-generated summaries,
  interview questions, and job suggestions on top of that baseline.
