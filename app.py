"""
AI-Powered Resume Analyzer & Job Recommendation System
Main Streamlit application entry point.
"""

import os
import sys

# ── Make sure sub-packages are importable when running from the project root ──
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from database.db_manager import (
    init_db, jobs_exist, insert_job, get_all_jobs, search_jobs,
    insert_resume, insert_recommendations,
)
from utils.pdf_extractor import extract_text
from models.resume_parser import parse_resume
from models.job_recommender import recommend_jobs
from data.sample_jobs import SAMPLE_JOBS

# ─── App bootstrap ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Resume Analyzer & Job Recommender",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialise DB and seed sample jobs once per process
@st.cache_resource
def bootstrap_database():
    init_db()
    if not jobs_exist():
        for job in SAMPLE_JOBS:
            insert_job(job)
    return True

bootstrap_database()

# ─── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
    /* ── Global ── */
    html, body, [class*="css"] { font-family: 'Segoe UI', sans-serif; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        border-right: 1px solid #6C63FF44;
    }

    /* ── Metric cards ── */
    div[data-testid="metric-container"] {
        background: #1E1E2E;
        border: 1px solid #6C63FF44;
        border-radius: 12px;
        padding: 16px;
    }

    /* ── Skill badges ── */
    .badge-green {
        display: inline-block;
        background: #1a472a;
        color: #4ade80;
        border: 1px solid #4ade80;
        border-radius: 20px;
        padding: 3px 12px;
        margin: 3px 2px;
        font-size: 0.78rem;
        font-weight: 500;
    }
    .badge-red {
        display: inline-block;
        background: #450a0a;
        color: #f87171;
        border: 1px solid #f87171;
        border-radius: 20px;
        padding: 3px 12px;
        margin: 3px 2px;
        font-size: 0.78rem;
        font-weight: 500;
    }
    .badge-blue {
        display: inline-block;
        background: #1e3a5f;
        color: #93c5fd;
        border: 1px solid #93c5fd;
        border-radius: 20px;
        padding: 3px 12px;
        margin: 3px 2px;
        font-size: 0.78rem;
        font-weight: 500;
    }
    .badge-purple {
        display: inline-block;
        background: #2e1065;
        color: #c4b5fd;
        border: 1px solid #c4b5fd;
        border-radius: 20px;
        padding: 3px 12px;
        margin: 3px 2px;
        font-size: 0.78rem;
        font-weight: 500;
    }

    /* ── Job cards ── */
    .job-card {
        background: #1E1E2E;
        border: 1px solid #6C63FF55;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 18px;
        transition: border-color 0.2s;
    }
    .job-card:hover { border-color: #6C63FF; }

    /* ── Score ring ── */
    .score-ring {
        width: 90px; height: 90px;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.5rem; font-weight: 700;
    }

    /* ── Section headers ── */
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #a78bfa;
        border-bottom: 1px solid #6C63FF44;
        padding-bottom: 6px;
        margin: 18px 0 10px 0;
    }

    /* ── Suggestion box ── */
    .suggestion-box {
        background: #1E1E2E;
        border-left: 4px solid #6C63FF;
        border-radius: 0 8px 8px 0;
        padding: 10px 16px;
        margin: 6px 0;
        font-size: 0.9rem;
    }

    /* Hide streamlit default footer ── */
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Session state initialisation ─────────────────────────────────────────────

if "parsed_resume" not in st.session_state:
    st.session_state.parsed_resume = None
if "recommendations" not in st.session_state:
    st.session_state.recommendations = []
if "resume_id" not in st.session_state:
    st.session_state.resume_id = None


# ─── Helper widgets ────────────────────────────────────────────────────────────

def render_badges(items, badge_class="badge-blue"):
    if not items:
        return "<i style='color:#666'>None found</i>"
    return " ".join(f'<span class="{badge_class}">{s}</span>' for s in items)


def score_color(score: float) -> str:
    if score >= 70:
        return "#4ade80"
    if score >= 40:
        return "#facc15"
    return "#f87171"


def render_score_ring(score: float):
    color = score_color(score)
    bg = "#1a472a" if score >= 70 else ("#713f12" if score >= 40 else "#450a0a")
    st.markdown(
        f"""
        <div style="text-align:center; margin: 10px 0;">
          <div style="
            width:100px; height:100px; border-radius:50%;
            background:{bg}; border: 4px solid {color};
            display:inline-flex; align-items:center; justify-content:center;
            font-size:1.7rem; font-weight:700; color:{color};">
            {int(score)}
          </div>
          <p style="margin-top:6px; font-size:0.85rem; color:#aaa;">Resume Score</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown(
        """
        <div style='text-align:center; padding: 10px 0 20px 0;'>
          <div style='font-size:2.5rem;'>📄</div>
          <h2 style='margin:0; color:#a78bfa; font-size:1.2rem;'>Resume Analyzer</h2>
          <p style='color:#888; font-size:0.8rem; margin:4px 0 0 0;'>AI-Powered Career Assistant</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigate",
        ["📋 Resume Analyzer", "💼 Job Recommendations", "🗂 Job Database", "📊 Analytics Dashboard"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    if st.session_state.parsed_resume:
        pr = st.session_state.parsed_resume
        st.markdown("**Current Resume**")
        st.markdown(f"👤 {pr.get('name') or 'Unknown'}")
        st.markdown(f"✉️ {pr.get('email') or '—'}")
        total_skills = len(pr.get('all_skills', []))
        st.markdown(f"🛠 {total_skills} skills detected")
        st.markdown(f"⏱ {pr.get('years_of_experience', 0)} yrs experience")
        st.markdown(f"🎯 Score: **{pr.get('resume_score', 0)}/100**")
        if st.button("🗑 Clear Resume"):
            st.session_state.parsed_resume = None
            st.session_state.recommendations = []
            st.session_state.resume_id = None
            st.rerun()
    else:
        st.info("No resume loaded yet.\nUpload one in **Resume Analyzer**.")

    st.markdown("---")
    st.markdown(
        """
        <div style='font-size:0.78rem; color:#666; text-align:center;'>
          Built with Streamlit · Python · SQLite<br>
          Skill matching · TF-IDF · Cosine Similarity
        </div>
        """,
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — RESUME ANALYZER
# ══════════════════════════════════════════════════════════════════════════════

def page_resume_analyzer():
    st.title("📋 Resume Analyzer")
    st.markdown("Upload your resume or paste the text below to get AI-powered insights.")

    # ── Input Section ──────────────────────────────────────────────────────────
    input_method = st.radio(
        "Choose input method",
        ["📁 Upload File", "✏️ Paste Text"],
        horizontal=True,
    )

    raw_text = ""

    if input_method == "📁 Upload File":
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF, DOCX, TXT)",
            type=["pdf", "docx", "doc", "txt"],
            help="Supported formats: PDF, DOCX, DOC, TXT",
        )
        if uploaded_file:
            with st.spinner("Extracting text from file…"):
                try:
                    file_bytes = uploaded_file.read()
                    raw_text = extract_text(file_bytes, uploaded_file.name)
                    if not raw_text.strip():
                        st.error("Could not extract text from this file. Try pasting the text directly.")
                    else:
                        st.success(f"✅ Extracted {len(raw_text):,} characters from **{uploaded_file.name}**")
                except Exception as exc:
                    st.error(f"Error reading file: {exc}")

    else:
        raw_text = st.text_area(
            "Paste your resume text here",
            height=280,
            placeholder="John Smith\njohn.smith@email.com | +1 (555) 123-4567\n\nSUMMARY\n5 years of experience in Python, Machine Learning, and Data Science…\n\nSKILLS\nPython, TensorFlow, PyTorch, scikit-learn, SQL, Docker, AWS…",
        )

        # Sample resume button
        if st.button("📝 Load Sample Resume"):
            raw_text = SAMPLE_RESUME_TEXT
            st.rerun()

    if st.button("🔍 Analyze Resume", type="primary", disabled=not raw_text.strip()):
        with st.spinner("Analyzing resume…"):
            try:
                parsed = parse_resume(raw_text)
                st.session_state.parsed_resume = parsed

                # Save to DB
                resume_id = insert_resume(
                    name=parsed.get("name", ""),
                    email=parsed.get("email", ""),
                    phone=parsed.get("phone", ""),
                    skills=parsed.get("skills", {}),
                    experience=parsed.get("experience", []),
                    education=parsed.get("education", []),
                    raw_text=raw_text,
                    resume_score=parsed.get("resume_score", 0),
                )
                st.session_state.resume_id = resume_id

                # Compute and cache recommendations
                jobs = get_all_jobs()
                recs = recommend_jobs(parsed, jobs, top_n=10)
                st.session_state.recommendations = recs

                if resume_id and recs:
                    insert_recommendations(resume_id, recs)

                st.success("✅ Analysis complete!")
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")

    # ── Results ────────────────────────────────────────────────────────────────
    pr = st.session_state.parsed_resume
    if not pr:
        st.markdown("---")
        st.info("👆 Upload a resume or paste text, then click **Analyze Resume** to see results.")
        return

    st.markdown("---")

    # Contact row
    col_score, col_info = st.columns([1, 4])
    with col_score:
        render_score_ring(pr.get("resume_score", 0))

    with col_info:
        st.markdown(f"## {pr.get('name') or '—'}")
        info_cols = st.columns(3)
        info_cols[0].markdown(f"📧 **Email:** {pr.get('email') or '—'}")
        info_cols[1].markdown(f"📞 **Phone:** {pr.get('phone') or '—'}")
        info_cols[2].markdown(f"⏱ **Experience:** {pr.get('years_of_experience', 0)} years")

    # Skills section
    st.markdown('<div class="section-header">🛠 Detected Skills</div>', unsafe_allow_html=True)
    categorized = pr.get("skills", {})
    if categorized:
        for category, skills in categorized.items():
            if skills:
                badge_colors = {
                    "Programming Languages": "badge-blue",
                    "Web Frameworks & Libraries": "badge-purple",
                    "Machine Learning & AI": "badge-green",
                    "Cloud & DevOps": "badge-red",
                    "Databases": "badge-blue",
                    "Data Science & Analytics": "badge-green",
                    "Soft Skills": "badge-purple",
                }
                badge_cls = badge_colors.get(category, "badge-blue")
                with st.expander(f"**{category}** ({len(skills)} skills)", expanded=True):
                    st.markdown(render_badges(skills, badge_cls), unsafe_allow_html=True)
    else:
        st.info("No skills detected. Make sure your resume text clearly lists your technical and soft skills.")

    # Skills chart
    if categorized:
        st.markdown('<div class="section-header">📊 Skills Distribution</div>', unsafe_allow_html=True)
        chart_data = {cat: len(skills) for cat, skills in categorized.items() if skills}
        if chart_data:
            fig = px.bar(
                x=list(chart_data.values()),
                y=list(chart_data.keys()),
                orientation="h",
                color=list(chart_data.values()),
                color_continuous_scale="Viridis",
                labels={"x": "Number of Skills", "y": "Category"},
                title="Skills by Category",
            )
            fig.update_layout(
                plot_bgcolor="#0E1117",
                paper_bgcolor="#0E1117",
                font_color="#FAFAFA",
                showlegend=False,
                coloraxis_showscale=False,
                margin=dict(l=10, r=10, t=40, b=10),
                height=350,
            )
            st.plotly_chart(fig, use_container_width=True)

    # Education
    education = pr.get("education", [])
    if education:
        st.markdown('<div class="section-header">🎓 Education</div>', unsafe_allow_html=True)
        for edu in education:
            cols = st.columns([3, 2, 1])
            cols[0].markdown(f"**{edu.get('degree', '—')}**")
            cols[1].markdown(edu.get("institution", ""))
            cols[2].markdown(edu.get("year", ""))

    # Experience
    experience = pr.get("experience", [])
    if experience:
        st.markdown('<div class="section-header">💼 Work Experience</div>', unsafe_allow_html=True)
        for exp in experience[:6]:
            date_str = ""
            if exp.get("start"):
                date_str = f"{exp.get('start')} – {exp.get('end', 'Present')}"
            with st.expander(f"**{exp.get('title') or 'Position'}** @ {exp.get('company') or 'Company'} {date_str}"):
                if exp.get("description"):
                    st.markdown(exp["description"])

    # Improvement suggestions
    suggestions = pr.get("suggestions", [])
    if suggestions:
        st.markdown('<div class="section-header">💡 Improvement Suggestions</div>', unsafe_allow_html=True)
        for suggestion in suggestions:
            st.markdown(
                f'<div class="suggestion-box">💡 {suggestion}</div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.caption("Navigate to **Job Recommendations** to see matched positions based on your resume.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — JOB RECOMMENDATIONS
# ══════════════════════════════════════════════════════════════════════════════

def page_job_recommendations():
    st.title("💼 Job Recommendations")

    pr = st.session_state.parsed_resume
    if not pr:
        st.warning("⚠️ No resume analysed yet. Please go to **Resume Analyzer** first.")
        return

    recs = st.session_state.recommendations
    if not recs:
        st.info("No recommendations found. Try re-running the analysis.")
        return

    # ── Filters ───────────────────────────────────────────────────────────────
    st.markdown("### Filters & Sorting")
    f_col1, f_col2, f_col3, f_col4 = st.columns(4)

    all_locations = sorted(set(r["location"] for r in recs if r.get("location")))
    all_job_types = sorted(set(r["job_type"] for r in recs if r.get("job_type")))

    with f_col1:
        sel_location = st.selectbox("Location", ["All"] + all_locations)
    with f_col2:
        sel_type = st.selectbox("Job Type", ["All"] + all_job_types)
    with f_col3:
        max_exp = st.slider("Max Experience Required (yrs)", 0, 10, 10)
    with f_col4:
        sort_by = st.selectbox("Sort By", ["Match Score ↓", "Experience ↑", "Company A–Z"])

    # Apply filters
    filtered = recs[:]
    if sel_location != "All":
        filtered = [r for r in filtered if r.get("location") == sel_location]
    if sel_type != "All":
        filtered = [r for r in filtered if r.get("job_type") == sel_type]
    filtered = [r for r in filtered if r.get("experience_required", 0) <= max_exp]

    if sort_by == "Match Score ↓":
        filtered.sort(key=lambda x: x["match_score"], reverse=True)
    elif sort_by == "Experience ↑":
        filtered.sort(key=lambda x: x.get("experience_required", 0))
    elif sort_by == "Company A–Z":
        filtered.sort(key=lambda x: x.get("company", ""))

    st.markdown(f"**{len(filtered)} position(s) found**")
    st.markdown("---")

    if not filtered:
        st.info("No jobs match the current filters.")
        return

    for rec in filtered:
        score = rec["match_score"]
        sc = score_color(score)

        st.markdown(
            f"""
            <div class="job-card">
              <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div>
                  <h3 style="margin:0; color:#a78bfa;">{rec['title']}</h3>
                  <p style="margin:2px 0; color:#ccc;">
                    🏢 {rec['company']} &nbsp;|&nbsp;
                    📍 {rec['location']} &nbsp;|&nbsp;
                    🕐 {rec['job_type']} &nbsp;|&nbsp;
                    ⏱ {rec['experience_required']}+ yrs
                  </p>
                  <p style="margin:2px 0; color:#aaa;">💰 {rec.get('salary_range', 'Not specified')}</p>
                </div>
                <div style="text-align:center; min-width:80px;">
                  <div style="
                    width:72px; height:72px; border-radius:50%;
                    background:#1a1a2e; border:3px solid {sc};
                    display:inline-flex; align-items:center; justify-content:center;
                    font-size:1.3rem; font-weight:700; color:{sc};">
                    {int(score)}%
                  </div>
                  <p style="margin:2px 0; font-size:0.75rem; color:#888;">Match</p>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Progress bar
        st.progress(int(score) / 100)

        skill_col1, skill_col2 = st.columns(2)
        with skill_col1:
            st.markdown("**✅ Matching Skills**")
            st.markdown(
                render_badges(rec.get("matching_skills", []), "badge-green"),
                unsafe_allow_html=True,
            )
        with skill_col2:
            st.markdown("**❌ Missing Skills**")
            st.markdown(
                render_badges(rec.get("missing_skills", []), "badge-red"),
                unsafe_allow_html=True,
            )

        with st.expander("📄 Job Description"):
            st.markdown(rec.get("description", "No description available."))

        st.markdown("<hr style='border-color:#333; margin:8px 0;'>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — JOB DATABASE
# ══════════════════════════════════════════════════════════════════════════════

def page_job_database():
    st.title("🗂 Job Database")
    st.markdown("Browse all available job postings.")

    # Search & filter bar
    s_col1, s_col2, s_col3 = st.columns([3, 2, 2])
    with s_col1:
        query = st.text_input("🔍 Search jobs", placeholder="e.g. Python, Data Scientist, Remote…")
    with s_col2:
        filter_type = st.selectbox("Job Type", ["All", "Full-time", "Part-time", "Contract", "Remote"])
    with s_col3:
        exp_filter = st.slider("Max Experience (yrs)", 0, 10, 10)

    if query.strip():
        jobs = search_jobs(query.strip())
    else:
        jobs = get_all_jobs()

    if filter_type != "All":
        jobs = [j for j in jobs if j.get("job_type", "") == filter_type]
    jobs = [j for j in jobs if j.get("experience_required", 0) <= exp_filter]

    st.markdown(f"**{len(jobs)} job(s) found**")
    st.markdown("---")

    if not jobs:
        st.info("No jobs match your search criteria.")
        return

    for job in jobs:
        with st.expander(
            f"**{job['title']}** @ {job['company']} — {job.get('location', '')} | 💰 {job.get('salary_range', 'N/A')}"
        ):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Description**")
                st.markdown(job.get("description", ""))
            with col2:
                st.markdown(f"**Job Type:** {job.get('job_type', '—')}")
                st.markdown(f"**Experience:** {job.get('experience_required', 0)}+ years")
                st.markdown(f"**Salary:** {job.get('salary_range', '—')}")
                st.markdown(f"**Location:** {job.get('location', '—')}")

            st.markdown("**Required Skills:**")
            st.markdown(
                render_badges(job.get("required_skills", []), "badge-blue"),
                unsafe_allow_html=True,
            )
            st.markdown("**Nice to Have:**")
            st.markdown(
                render_badges(job.get("nice_to_have_skills", []), "badge-purple"),
                unsafe_allow_html=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — ANALYTICS DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def page_analytics():
    st.title("📊 Analytics Dashboard")
    st.markdown("Market insights from the job database.")

    jobs = get_all_jobs()
    if not jobs:
        st.info("No jobs in the database yet.")
        return

    df_jobs = pd.DataFrame(jobs)

    # ── KPI row ───────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Jobs", len(jobs))

    avg_exp = df_jobs["experience_required"].mean() if "experience_required" in df_jobs else 0
    k2.metric("Avg Experience Required", f"{avg_exp:.1f} yrs")

    unique_companies = df_jobs["company"].nunique() if "company" in df_jobs else 0
    k3.metric("Companies", unique_companies)

    unique_locations = df_jobs["location"].nunique() if "location" in df_jobs else 0
    k4.metric("Locations", unique_locations)

    st.markdown("---")

    # ── Top in-demand skills ──────────────────────────────────────────────────
    skill_counts: dict = {}
    for job in jobs:
        for skill in job.get("required_skills", []):
            skill_counts[skill] = skill_counts.get(skill, 0) + 1

    if skill_counts:
        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        skill_df = pd.DataFrame(top_skills, columns=["Skill", "Demand"])

        fig_skills = px.bar(
            skill_df,
            x="Demand",
            y="Skill",
            orientation="h",
            color="Demand",
            color_continuous_scale="Plasma",
            title="Top 20 In-Demand Skills",
        )
        fig_skills.update_layout(
            plot_bgcolor="#0E1117",
            paper_bgcolor="#0E1117",
            font_color="#FAFAFA",
            coloraxis_showscale=False,
            showlegend=False,
            height=550,
            margin=dict(l=10, r=10, t=40, b=10),
            yaxis={"categoryorder": "total ascending"},
        )
        st.plotly_chart(fig_skills, use_container_width=True)

    chart_col1, chart_col2 = st.columns(2)

    # ── Experience level distribution ─────────────────────────────────────────
    with chart_col1:
        if "experience_required" in df_jobs:
            def exp_label(yrs):
                if yrs == 0:
                    return "Entry (0 yrs)"
                if yrs <= 2:
                    return "Junior (1–2 yrs)"
                if yrs <= 4:
                    return "Mid (3–4 yrs)"
                return "Senior (5+ yrs)"

            df_jobs["exp_level"] = df_jobs["experience_required"].apply(exp_label)
            exp_counts = df_jobs["exp_level"].value_counts().reset_index()
            exp_counts.columns = ["Level", "Count"]

            fig_exp = px.pie(
                exp_counts,
                names="Level",
                values="Count",
                title="Experience Level Distribution",
                color_discrete_sequence=px.colors.sequential.Plasma,
            )
            fig_exp.update_layout(
                plot_bgcolor="#0E1117",
                paper_bgcolor="#0E1117",
                font_color="#FAFAFA",
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_exp, use_container_width=True)

    # ── Job type distribution ─────────────────────────────────────────────────
    with chart_col2:
        if "job_type" in df_jobs:
            type_counts = df_jobs["job_type"].value_counts().reset_index()
            type_counts.columns = ["Type", "Count"]

            fig_type = px.pie(
                type_counts,
                names="Type",
                values="Count",
                title="Job Type Distribution",
                color_discrete_sequence=px.colors.sequential.Viridis,
            )
            fig_type.update_layout(
                plot_bgcolor="#0E1117",
                paper_bgcolor="#0E1117",
                font_color="#FAFAFA",
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_type, use_container_width=True)

    # ── Salary insights ────────────────────────────────────────────────────────
    st.markdown("### 💰 Salary Ranges by Role")
    salary_data = [
        {
            "title": j.get("title", ""),
            "salary": j.get("salary_range", ""),
            "experience": j.get("experience_required", 0),
        }
        for j in jobs
        if j.get("salary_range")
    ]
    if salary_data:
        sal_df = pd.DataFrame(salary_data)

        def parse_salary_midpoint(s):
            import re
            nums = re.findall(r"\d[\d,]*", s)
            vals = [int(n.replace(",", "")) for n in nums if int(n.replace(",", "")) > 1000]
            return sum(vals) / len(vals) if vals else 0

        sal_df["midpoint"] = sal_df["salary"].apply(parse_salary_midpoint)
        sal_df = sal_df[sal_df["midpoint"] > 0].sort_values("midpoint", ascending=True)

        fig_sal = px.bar(
            sal_df,
            x="midpoint",
            y="title",
            orientation="h",
            color="experience",
            color_continuous_scale="Blues",
            title="Estimated Salary Midpoints by Role",
            labels={"midpoint": "Salary ($)", "title": "Role", "experience": "Exp (yrs)"},
            text=sal_df["salary"],
        )
        fig_sal.update_traces(textposition="outside")
        fig_sal.update_layout(
            plot_bgcolor="#0E1117",
            paper_bgcolor="#0E1117",
            font_color="#FAFAFA",
            height=600,
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig_sal, use_container_width=True)

    # ── Resume analytics if available ─────────────────────────────────────────
    pr = st.session_state.parsed_resume
    if pr:
        st.markdown("---")
        st.markdown("### 🧑 Your Skills vs Market Demand")
        your_skills = set(pr.get("all_skills", []))
        in_demand_top = {s for s, _ in (top_skills[:20] if skill_counts else [])}

        if your_skills and in_demand_top:
            matched = your_skills & in_demand_top
            missing = in_demand_top - your_skills

            m_col1, m_col2 = st.columns(2)
            with m_col1:
                st.markdown(f"**You have {len(matched)}/{len(in_demand_top)} top in-demand skills**")
                st.markdown(render_badges(sorted(matched), "badge-green"), unsafe_allow_html=True)
            with m_col2:
                st.markdown("**Top in-demand skills you could add**")
                st.markdown(render_badges(sorted(missing)[:10], "badge-red"), unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SAMPLE RESUME TEXT
# ══════════════════════════════════════════════════════════════════════════════

SAMPLE_RESUME_TEXT = """
Jane Doe
jane.doe@email.com | +1 (415) 555-9876 | San Francisco, CA
linkedin.com/in/janedoe | github.com/janedoe

PROFESSIONAL SUMMARY
Results-driven Data Scientist with 5 years of experience building machine learning models and
data pipelines. Passionate about NLP, deep learning, and scalable ML systems.

SKILLS
Programming Languages: Python, R, SQL, JavaScript
Machine Learning: scikit-learn, TensorFlow, PyTorch, Keras, XGBoost, LightGBM
NLP: BERT, Hugging Face, spaCy, NLTK
Data: Pandas, NumPy, Matplotlib, Seaborn, Plotly, Tableau, Power BI
Databases: PostgreSQL, MongoDB, Redis, MySQL
Cloud & DevOps: AWS, Docker, Kubernetes, Airflow, CI/CD, Git, GitHub Actions
Soft Skills: Leadership, Communication, Agile, Scrum, Project Management, Problem Solving

EXPERIENCE

Senior Data Scientist – TechCorp Analytics, San Francisco, CA
Jan 2022 – Present
- Built end-to-end ML pipelines reducing churn prediction error by 23%
- Deployed NLP models for customer sentiment analysis serving 2M requests/day
- Led a team of 4 data scientists; introduced MLflow for experiment tracking

Data Scientist – DataDriven Inc., New York, NY
Jun 2019 – Dec 2021
- Developed recommendation engine using collaborative filtering (AUC 0.91)
- Created Tableau dashboards used by C-level executives for KPI monitoring
- Migrated ETL workflows to Apache Airflow on AWS

Junior Data Analyst – Analytics Hub, Boston, MA
Aug 2018 – May 2019
- Wrote complex SQL queries for business reporting
- Built Excel/Power BI dashboards for operations team

EDUCATION

Master of Science in Computer Science (Machine Learning)
Stanford University, 2018

Bachelor of Engineering in Information Technology
University of Michigan, 2016

CERTIFICATIONS
- AWS Certified Machine Learning Specialty
- Google Professional Data Engineer
"""


# ─── Router ───────────────────────────────────────────────────────────────────

if page == "📋 Resume Analyzer":
    page_resume_analyzer()
elif page == "💼 Job Recommendations":
    page_job_recommendations()
elif page == "🗂 Job Database":
    page_job_database()
elif page == "📊 Analytics Dashboard":
    page_analytics()
