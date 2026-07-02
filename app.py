import streamlit as st
from dotenv import load_dotenv
import plotly.graph_objects as go

from agents.resume_analyzer import analyze_resume
from utils.scoring import score_band, score_breakdown_table
from utils.report import build_pdf_report

load_dotenv()

st.set_page_config(page_title="AI Resume Analyzer", page_icon="🤖", layout="wide")

CSS = """
<style>
    .block-container { padding-top: 1.5rem; }
    .stAlert { border-radius: 0.7rem; }
    .overview-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 1.25rem;
        padding: 1.3rem 1.4rem;
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .overview-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 22px 48px rgba(15, 23, 42, 0.12);
    }
    .overview-card h4 {
        margin: 0;
        color: #0f172a;
        font-size: 0.95rem;
        letter-spacing: 0.02em;
        text-transform: uppercase;
        opacity: 0.86;
    }
    .overview-card .value {
        margin: 0.55rem 0 0;
        color: #0f172a;
        font-size: 2.2rem;
        font-weight: 700;
        line-height: 1;
    }
    .overview-card .subtitle {
        margin: 0.55rem 0 0;
        color: #475569;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    .overview-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 1rem;
    }
    .overview-summary {
        background: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 1rem;
        padding: 1rem 1.2rem;
        color: #334155;
    }
    .fit-badge {
        display: inline-block;
        padding: 0.35rem 0.9rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.9rem;
        letter-spacing: 0.02em;
    }
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

BADGE_COLORS = {
    "Excellent Fit": ("#dcfce7", "#166534"),
    "Strong Fit": ("#dbeafe", "#1e40af"),
    "Moderate Fit": ("#fef9c3", "#854d0e"),
    "Needs Work": ("#fee2e2", "#991b1b"),
}


def render_score_gauge(overall_score: int) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=overall_score,
            number={"suffix": "%"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#4f46e5"},
                "steps": [
                    {"range": [0, 50], "color": "#fee2e2"},
                    {"range": [50, 70], "color": "#fef9c3"},
                    {"range": [70, 85], "color": "#dbeafe"},
                    {"range": [85, 100], "color": "#dcfce7"},
                ],
            },
        )
    )
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=30, b=10))
    return fig


def render_breakdown_chart(rows) -> go.Figure:
    labels = [row["metric"] for row in rows]
    values = [row["score"] for row in rows]
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color="#4f46e5"),
            text=[f"{v}%" for v in values],
            textposition="outside",
        )
    )
    fig.update_layout(
        xaxis=dict(range=[0, 100], title="Score"),
        height=260,
        margin=dict(l=10, r=30, t=10, b=10),
    )
    return fig


with st.sidebar:
    st.title("🤖 AI Resume Analyzer")
    st.caption("Upload a resume, paste a job description, and get an ATS-style assessment.")

    st.divider()
    st.markdown("### What this app does")
    st.markdown("- Extracts text from PDF, DOCX, and TXT resumes")
    st.markdown("- Compares resume content against the job description")
    st.markdown("- Scores ATS compatibility and skill alignment")
    st.markdown("- Suggests interview questions based on the match")
    st.markdown("- Exports a downloadable PDF report")

st.title("Resume Analysis Workspace")
st.write("Upload a candidate resume and paste the target job description to generate an instant analysis.")

col1, col2 = st.columns([1, 1], gap="large")
with col1:
    uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx", "txt"])
with col2:
    default_jd = (
        "Data Scientist with strong Python, machine learning, SQL, and storytelling skills. "
        "Experience building production models, analytics dashboards, and cross-functional collaboration."
    )
    job_description = st.text_area("Job Description", value=default_jd, height=220)

if st.button("Analyze Resume", type="primary", use_container_width=True):
    if uploaded_file is None:
        st.error("Please upload a resume file before analyzing.")
    elif not job_description.strip():
        st.error("Please paste a job description before analyzing.")
    else:
        with st.spinner("Analyzing resume and matching it to the role..."):
            result = analyze_resume(uploaded_file, job_description)
        st.session_state["last_result"] = result
        st.session_state["last_filename"] = getattr(uploaded_file, "name", "resume")

result = st.session_state.get("last_result")

if result is None:
    st.info("Upload a resume and click analyze to begin.")
elif not result.get("is_resume", True):
    st.warning("This file does not appear to be a valid resume. Please upload a resume PDF, DOCX, or TXT file.")
    st.info(result.get("summary", "Please upload a valid resume."))
    st.markdown("### Extracted text preview")
    st.text_area("Uploaded document text", result.get("resume_text", ""), height=260)
else:
    st.success("Analysis complete")

    overall_score = result.get("overall_score", 0)
    ats_score = result.get("ats_score", 0)
    skills_match = result.get("skills_match", 0)
    experience_match = result.get("experience_match", 0)
    fit_label = score_band(overall_score)
    bg, fg = BADGE_COLORS.get(fit_label, ("#e2e8f0", "#0f172a"))

    top, mid = st.columns([3, 2], gap="large")
    with top:
        header_col, badge_col = st.columns([3, 1])
        with header_col:
            st.markdown("## Resume match overview")
        with badge_col:
            st.markdown(
                f"<span class='fit-badge' style='background:{bg};color:{fg};'>{fit_label}</span>",
                unsafe_allow_html=True,
            )

        st.markdown("<div class='overview-grid'>", unsafe_allow_html=True)
        metric_values = [
            ("Overall Match", overall_score, "Weighted blend of keywords, skills, ATS, and experience."),
            ("ATS Readiness", ats_score, "How easily ATS can parse the resume."),
            ("Skill Match", skills_match, "How many core skills align to the role."),
            ("Experience Match", experience_match, "How well experience fits the target seniority."),
        ]
        for metric, value, subtitle in metric_values:
            st.markdown(
                f"<div class='overview-card'><h4>{metric}</h4><p class='value'>{value}%</p><p class='subtitle'>{subtitle}</p></div>",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            st.plotly_chart(render_score_gauge(overall_score), use_container_width=True)
        with chart_col2:
            breakdown_rows = score_breakdown_table(overall_score, ats_score, skills_match, experience_match)
            st.plotly_chart(render_breakdown_chart(breakdown_rows), use_container_width=True)

    with mid:
        st.markdown("## Resume sections extracted")
        parsed = result.get("parsed_sections", {})
        st.markdown("<div class='overview-summary'>", unsafe_allow_html=True)
        st.write("**Summary:**")
        st.write((parsed.get("summary", "N/A") or "N/A")[:160] + "...")
        st.write("**Experience:**")
        st.write((parsed.get("experience", "N/A") or "N/A")[:160] + "...")
        st.write("**Skills:**")
        st.write(", ".join(result.get("skills_list", [])[:12]) or "None detected")
        st.write("**Matched skills:**")
        st.write(", ".join(result.get("matched_skills", [])) or "None")
        st.write("**Missing skills:**")
        st.write(result.get("missing_skills_count", 0))
        if result.get("missing_skills"):
            st.write("**Missing skill list:**")
            st.write(", ".join(result.get("missing_skills", [])[:12]) or "None")
        if result.get("recommendations"):
            st.write("**Recommendations:**")
            st.write(result.get("recommendations"))
        st.markdown("</div>", unsafe_allow_html=True)

    ats_report = result.get("ats_report", {})
    if ats_report:
        with st.expander("ATS Compatibility Report", expanded=True):
            st.write(f"**Status:** {ats_report.get('status', 'N/A')}")
            if ats_report.get("sections_found"):
                st.write(f"**Sections detected:** {', '.join(ats_report['sections_found'])}")
            st.write("**Checks:**")
            for check in ats_report.get("checks", []):
                status = "✅" if check.get("passed") else "⚠️"
                st.write(f"{status} {check.get('name')}")
            if ats_report.get("recommendations"):
                st.markdown("**Recommendations:**")
                for rec in ats_report.get("recommendations", []):
                    st.write(f"- {rec}")

    st.markdown("## Analysis Results")
    st.subheader("Resume Summary")
    st.write(result["summary"])

    st.subheader("Matched Skills")
    for skill in result["skills"]:
        st.progress(skill["match"] / 100, text=skill["name"])

    tabs = st.tabs(["Insights", "Interview Questions", "Improvement & Suggested Jobs"])
    with tabs[0]:
        st.write("**Insights**")
        for insight in result["insights"]:
            st.markdown(f"- {insight}")
        if result.get("suggested_project"):
            st.markdown("### Suggested Project")
            st.write(result["suggested_project"])
    with tabs[1]:
        st.write("**Interview Questions**")
        for question in result["interview_questions"]:
            st.markdown(f"- {question}")
    with tabs[2]:
        st.write("**Improvement Areas**")
        improvement_areas = result.get("improvement_areas", [])
        if isinstance(improvement_areas, list) and improvement_areas:
            for area in improvement_areas:
                st.markdown(f"- {area}")
        elif improvement_areas:
            st.markdown(f"- {improvement_areas}")
        else:
            st.write("No improvement areas were identified.")

        st.write("**Suggested Jobs**")
        suggested_jobs = result.get("suggested_jobs", [])
        if isinstance(suggested_jobs, list) and suggested_jobs:
            for job in suggested_jobs:
                st.markdown(f"- {job}")
        elif suggested_jobs:
            st.markdown(f"- {suggested_jobs}")
        else:
            st.write("No suggested jobs are available.")

        if result.get("suggested_project"):
            st.markdown("---")
            st.markdown("### Suggested Project")
            st.write(result["suggested_project"])

    st.markdown("## Export")
    pdf_bytes = build_pdf_report(result, st.session_state.get("last_filename", "resume"))
    st.download_button(
        "📄 Download PDF Report",
        data=pdf_bytes,
        file_name="resume_analysis_report.pdf",
        mime="application/pdf",
        use_container_width=True,
    )
