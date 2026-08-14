# 📄 AI-Powered Resume Analyzer & Job Recommendation System

A fully local, AI-powered web application built with Python and Streamlit that analyzes resumes and recommends matching job positions using NLP and Machine Learning.

---

## 🚀 Features

- **Resume Parsing** — Extracts name, email, phone, skills, education, and work experience from PDF, DOCX, or plain text
- **Skill Detection** — Identifies 130+ skills across 10 categories using keyword matching
- **Resume Scoring** — Scores your resume from 0–100 based on completeness and richness
- **Improvement Suggestions** — Actionable tips to improve your resume
- **Job Recommendations** — Matches your resume against 24+ job postings using TF-IDF and cosine similarity
- **Skill Gap Analysis** — Shows which required skills you have (green) and which you're missing (red)
- **Job Database** — Browse and search all available job postings
- **Analytics Dashboard** — Market insights: top in-demand skills, salary ranges, experience distribution

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| ML / Recommendation | scikit-learn (TF-IDF + Cosine Similarity) |
| NLP / Text Processing | NLTK |
| Resume Parsing | Regex + Keyword Matching |
| File Extraction | pdfplumber, PyPDF2, python-docx |
| Database | SQLite |
| Charts | Plotly |

---

## 📁 Project Structure

```
resume_analyzer/
├── app.py                    # Main Streamlit application (4 pages)
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── .streamlit/
│   └── config.toml           # Dark purple UI theme
├── data/
│   ├── __init__.py
│   └── sample_jobs.py        # 24 realistic job postings
├── database/
│   ├── __init__.py
│   └── db_manager.py         # SQLite CRUD operations
├── models/
│   ├── __init__.py
│   ├── skill_extractor.py    # 130+ skills across 10 categories
│   ├── resume_parser.py      # Resume section parser
│   └── job_recommender.py    # TF-IDF recommendation engine
└── utils/
    ├── __init__.py
    ├── pdf_extractor.py      # PDF / DOCX / TXT file reader
    └── text_processor.py     # NLTK text cleaning & tokenization
```

---

## ⚙️ Installation & Setup

### 1. Clone or download the project

```bash
cd "AI POWERED RESUME ANALYZER & JOB RECOMMENDATION SYSTEM"
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
```

### 3. Install dependencies

```bash
cd resume_analyzer
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

Then open **http://localhost:8501** in your browser.

> The SQLite database is created automatically on first run and seeded with 24 sample job postings. No manual database setup required.

---

## 📖 How to Use

### Resume Analyzer Page
1. Choose **Upload File** (PDF, DOCX, TXT) or **Paste Text**
2. Click **🔍 Analyze Resume**
3. View extracted contact info, detected skills, resume score, and suggestions

### Job Recommendations Page
- Automatically populated after analyzing a resume
- Filter by location, job type, and experience level
- Sort by match score, experience, or company name
- Each job card shows matching skills (green) and missing skills (red)

### Job Database Page
- Search jobs by keyword (title, company, skill, location)
- Filter by job type and experience level
- Expand any job to see full details

### Analytics Dashboard
- View top 20 in-demand skills across all jobs
- Salary range estimates by role
- Experience level and job type distribution
- Your skills compared against market demand

---

## 📋 Sample Resume Text (for testing)

Paste this into the **Paste Text** input to test the app:

```
John Smith
john.smith@email.com | +1 (312) 555-7890 | Chicago, IL

PROFESSIONAL SUMMARY
Experienced Software Engineer with 6 years of experience in full stack development,
cloud infrastructure, and machine learning.

SKILLS
Programming Languages: Python, JavaScript, TypeScript, Java, SQL
Web Frameworks: React, Node.js, Django, FastAPI, Express.js
Machine Learning: scikit-learn, TensorFlow, PyTorch, Pandas, NumPy
Databases: PostgreSQL, MongoDB, MySQL, Redis
Cloud & DevOps: AWS, Docker, Kubernetes, Jenkins, CI/CD, Terraform, Git
Soft Skills: Agile, Scrum, Leadership, Communication, Problem Solving

EXPERIENCE

Senior Software Engineer – CloudBase Solutions, Chicago, IL
Jan 2021 – Present
- Designed and deployed microservices on AWS using Docker and Kubernetes
- Built REST APIs with FastAPI and Django serving 500K+ daily requests

Software Engineer – Startup Ventures, New York, NY
Jun 2018 – Dec 2020
- Developed full stack web applications using React and Node.js
- Integrated machine learning models into production APIs

EDUCATION
Master of Science in Computer Science – University of Illinois, 2017
Bachelor of Engineering in Software Engineering – Purdue University, 2015
```

---

## 🗄️ Database Schema

**resumes** — stores parsed resume data
```
id, name, email, phone, skills (JSON), experience (JSON),
education (JSON), raw_text, resume_score, created_at
```

**jobs** — stores job postings
```
id, title, company, description, required_skills (JSON),
nice_to_have_skills (JSON), experience_required, salary_range,
location, job_type, created_at
```

**recommendations** — stores match results
```
id, resume_id, job_id, match_score, matching_skills (JSON),
missing_skills (JSON), created_at
```

---

## 🧠 How the Recommendation Engine Works

1. **Skill Match Score (60%)** — Jaccard-style overlap between your skills and job's required skills
2. **TF-IDF Similarity (40%)** — Cosine similarity between your resume text and job description using TF-IDF vectors
3. Final score = `0.6 × skill_match + 0.4 × tfidf_similarity` (scaled to 0–100)

---

## 📦 Dependencies

```
streamlit==1.35.0
pandas==2.2.2
numpy==1.26.4
scikit-learn==1.5.0
nltk==3.8.1
PyPDF2==3.0.1
pdfplumber==0.11.0
python-docx==1.1.2
plotly==5.22.0
Pillow==10.3.0
```

---

## 📝 Notes

- No spaCy model downloads required — skill extraction uses pure regex and keyword matching
- The app works fully offline after initial `pip install`
- All data is stored locally in `resume_analyzer.db` (SQLite file created automatically)
- NLTK datasets (`punkt`, `stopwords`) are downloaded silently on first run

---

## 📸 Pages Overview

| Page | Description |
|---|---|
| 📋 Resume Analyzer | Upload/paste resume, view extracted data and score |
| 💼 Job Recommendations | Top 10 matched jobs with skill gap analysis |
| 🗂 Job Database | Browse and search all job postings |
| 📊 Analytics Dashboard | Market trends and skills insights |
