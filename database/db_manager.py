import sqlite3
import json
import os
from datetime import datetime
from typing import Optional, List, Dict, Any


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resume_analyzer.db")


def get_connection() -> sqlite3.Connection:
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize the database, creating all tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            skills TEXT,
            experience TEXT,
            education TEXT,
            raw_text TEXT,
            resume_score INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            description TEXT,
            required_skills TEXT,
            nice_to_have_skills TEXT,
            experience_required INTEGER DEFAULT 0,
            salary_range TEXT,
            location TEXT,
            job_type TEXT DEFAULT 'Full-time',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_id INTEGER,
            job_id INTEGER,
            match_score REAL,
            matching_skills TEXT,
            missing_skills TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (resume_id) REFERENCES resumes(id),
            FOREIGN KEY (job_id) REFERENCES jobs(id)
        )
    """)

    conn.commit()
    conn.close()


# ─── Resume CRUD ──────────────────────────────────────────────────────────────

def insert_resume(
    name: str,
    email: str,
    phone: str,
    skills: Dict,
    experience: List,
    education: List,
    raw_text: str,
    resume_score: int = 0,
) -> int:
    """Insert a resume record and return its id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO resumes (name, email, phone, skills, experience, education, raw_text, resume_score, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            email,
            phone,
            json.dumps(skills),
            json.dumps(experience),
            json.dumps(education),
            raw_text,
            resume_score,
            datetime.now().isoformat(),
        ),
    )
    resume_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return resume_id


def get_resume(resume_id: int) -> Optional[Dict]:
    """Retrieve a resume by id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return _deserialize_resume(dict(row))
    return None


def get_all_resumes() -> List[Dict]:
    """Return all resumes."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM resumes ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [_deserialize_resume(dict(r)) for r in rows]


def delete_resume(resume_id: int) -> None:
    """Delete a resume and its related recommendations."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM recommendations WHERE resume_id = ?", (resume_id,))
    cursor.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
    conn.commit()
    conn.close()


def _deserialize_resume(row: Dict) -> Dict:
    for key in ("skills", "experience", "education"):
        if row.get(key) and isinstance(row[key], str):
            try:
                row[key] = json.loads(row[key])
            except (json.JSONDecodeError, TypeError):
                row[key] = {}
    return row


# ─── Job CRUD ─────────────────────────────────────────────────────────────────

def insert_job(job: Dict) -> int:
    """Insert a job posting and return its id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO jobs
            (title, company, description, required_skills, nice_to_have_skills,
             experience_required, salary_range, location, job_type, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job.get("title", ""),
            job.get("company", ""),
            job.get("description", ""),
            json.dumps(job.get("required_skills", [])),
            json.dumps(job.get("nice_to_have_skills", [])),
            job.get("experience_required", 0),
            job.get("salary_range", ""),
            job.get("location", ""),
            job.get("job_type", "Full-time"),
            datetime.now().isoformat(),
        ),
    )
    job_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return job_id


def get_job(job_id: int) -> Optional[Dict]:
    """Retrieve a job by id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return _deserialize_job(dict(row))
    return None


def get_all_jobs() -> List[Dict]:
    """Return all jobs."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [_deserialize_job(dict(r)) for r in rows]


def search_jobs(query: str) -> List[Dict]:
    """Full-text search over title, company, description."""
    conn = get_connection()
    cursor = conn.cursor()
    like = f"%{query}%"
    cursor.execute(
        """
        SELECT * FROM jobs
        WHERE title LIKE ? OR company LIKE ? OR description LIKE ? OR location LIKE ?
        ORDER BY created_at DESC
        """,
        (like, like, like, like),
    )
    rows = cursor.fetchall()
    conn.close()
    return [_deserialize_job(dict(r)) for r in rows]


def _deserialize_job(row: Dict) -> Dict:
    for key in ("required_skills", "nice_to_have_skills"):
        if row.get(key) and isinstance(row[key], str):
            try:
                row[key] = json.loads(row[key])
            except (json.JSONDecodeError, TypeError):
                row[key] = []
    return row


def jobs_exist() -> bool:
    """Return True if at least one job is present in the table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM jobs")
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


# ─── Recommendation CRUD ──────────────────────────────────────────────────────

def insert_recommendations(resume_id: int, recommendations: List[Dict]) -> None:
    """Bulk-insert recommendations for a resume (replaces any existing ones)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM recommendations WHERE resume_id = ?", (resume_id,))
    for rec in recommendations:
        cursor.execute(
            """
            INSERT INTO recommendations
                (resume_id, job_id, match_score, matching_skills, missing_skills, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                resume_id,
                rec.get("job_id"),
                rec.get("match_score", 0.0),
                json.dumps(rec.get("matching_skills", [])),
                json.dumps(rec.get("missing_skills", [])),
                datetime.now().isoformat(),
            ),
        )
    conn.commit()
    conn.close()


def get_recommendations_for_resume(resume_id: int) -> List[Dict]:
    """Return saved recommendations for a given resume."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT r.*, j.title, j.company, j.location, j.salary_range, j.job_type,
               j.experience_required, j.required_skills, j.nice_to_have_skills
        FROM recommendations r
        JOIN jobs j ON r.job_id = j.id
        WHERE r.resume_id = ?
        ORDER BY r.match_score DESC
        """,
        (resume_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        item = dict(row)
        for key in ("matching_skills", "missing_skills", "required_skills", "nice_to_have_skills"):
            if item.get(key) and isinstance(item[key], str):
                try:
                    item[key] = json.loads(item[key])
                except (json.JSONDecodeError, TypeError):
                    item[key] = []
        result.append(item)
    return result
