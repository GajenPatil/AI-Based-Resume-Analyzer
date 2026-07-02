from __future__ import annotations


def get_resume_analysis_prompt(resume_text: str, job_description: str) -> str:
    return f"""You are an expert recruitment analyst for an end-semester AI project.

Compare the resume to the job description and return a JSON object with the following keys:
- summary
- interview_questions (list of 3 questions)
- improvement_recommendations (list of 3 items)
- suggested_jobs (list of 3 specific roles that fit the candidate profile)
- top_skills (list of the strongest skills from the resume)
- gaps (one short sentence about missing keywords or gaps)
- suggested_project (one short project idea to improve fit)

Use the resume sections to determine the candidate's strongest skills and most realistic job matches. Prioritize jobs that align with the resume content; use the job description only to understand the target role.

Use the extracted resume skills to generate suggested_jobs that reflect the candidate's actual experience. If the resume shows Python, SQL, or analytics skills, suggest data roles. If it shows React, Node.js, or front-end frameworks, suggest software roles. Do not suggest jobs unrelated to the resume.

Return exactly 3 job titles in the suggested_jobs list. Do not use generic placeholders, descriptive phrases, or non-job-title text. Examples: "Data Analyst", "Frontend Developer", "Product Manager".

Resume:
{resume_text}

Job Description:
{job_description}

Instructions:
- Return only valid JSON.
- Do not include any markdown, headings, or prose outside the JSON object.
- If a field cannot be derived, return an empty string or empty list for that field.
- Example response:
  {
    "summary": "Candidate has strong data skills but needs more cloud experience.",
    "interview_questions": ["Question 1", "Question 2", "Question 3"],
    "improvement_recommendations": ["Recommendation 1", "Recommendation 2", "Recommendation 3"],
    "suggested_jobs": ["Data Analyst", "Business Intelligence Analyst", "Analytics Consultant"],
    "top_skills": ["Python", "SQL", "Tableau"],
    "gaps": "Add more cloud and deployment experience.",
    "suggested_project": "Build an end-to-end ML deployment pipeline."
  }
"""


def get_skill_match_prompt(resume_text: str, job_description: str) -> str:
    return f"""You are an AI hiring assistant. Compare the resume to the job description and identify:
1. The most important skills in the job description.
2. Which of those skills are present in the resume.
3. Which important skills are missing or weakly represented.
4. A short recommendation for how the resume could improve the skill match.

Resume:
{resume_text}

Job Description:
{job_description}

Instructions:
- Return a valid JSON object with keys: matched_skills, missing_skills, recommendations.
- Example:
  {
    "matched_skills": ["Python", "SQL"],
    "missing_skills": ["Docker", "AWS"],
    "recommendations": "Add industry tools and cloud keywords to improve match."
  }
- Keep the answer concise and focused on skill matching.
"""


def get_interview_prompt(domain: str, experience: str, skills: str, previous_experience: str) -> str:
    return f"""You are an expert Technical Interviewer and Hiring Manager at a top-tier company.

### Candidate Profile
* **Domain:** {domain}
* **Experience Level:** {experience}
* **Key Skills:** {skills}
* **Background & Projects:** {previous_experience}

### Instructions
Generate a structured interview preparation guide with:
1. 5 technical questions
2. 3 practical scenarios
3. 3 behavioral questions
4. 1 model answer for a technical and a behavioral question
5. 3 preparation tips
"""