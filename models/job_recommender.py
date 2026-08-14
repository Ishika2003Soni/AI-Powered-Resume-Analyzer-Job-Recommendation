from typing import Dict, List, Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from models.skill_extractor import skills_to_text


# ─── Score weights ─────────────────────────────────────────────────────────────
SKILL_MATCH_WEIGHT = 0.60
TFIDF_WEIGHT = 0.40


def _job_to_document(job: Dict) -> str:
    """Convert a job dict to a single searchable text document."""
    parts = [
        job.get("title", ""),
        job.get("company", ""),
        job.get("description", ""),
        " ".join(job.get("required_skills", [])),
        " ".join(job.get("nice_to_have_skills", [])),
        job.get("location", ""),
        job.get("job_type", ""),
    ]
    return " ".join(p for p in parts if p)


def _skill_match_score(resume_skills: List[str], required_skills: List[str]) -> float:
    """
    Jaccard-style skill match: |intersection| / |required_skills|.
    Falls back to 0 if required_skills is empty.
    """
    if not required_skills:
        return 0.0
    resume_set = {s.lower().strip() for s in resume_skills}
    required_set = {s.lower().strip() for s in required_skills}
    matched = resume_set & required_set
    return len(matched) / len(required_set)


def _get_matching_and_missing(
    resume_skills: List[str], required_skills: List[str]
) -> tuple:
    """Return (matching_skills, missing_skills) lists."""
    resume_set = {s.lower().strip() for s in resume_skills}
    required_lower_map = {s.lower().strip(): s for s in required_skills}
    matching = [required_lower_map[s] for s in required_lower_map if s in resume_set]
    missing = [required_lower_map[s] for s in required_lower_map if s not in resume_set]
    return sorted(matching), sorted(missing)


def recommend_jobs(
    parsed_resume: Dict[str, Any],
    jobs: List[Dict],
    top_n: int = 10,
) -> List[Dict]:
    """
    Compute job recommendations for a parsed resume.

    Parameters
    ----------
    parsed_resume : output of resume_parser.parse_resume()
    jobs          : list of job dicts from the database
    top_n         : how many top results to return

    Returns
    -------
    List of recommendation dicts sorted by match_score descending.
    Each dict contains:
        job_id, title, company, location, salary_range, job_type,
        experience_required, required_skills, nice_to_have_skills,
        match_score (0-100), matching_skills, missing_skills, skill_coverage
    """
    if not jobs:
        return []

    resume_skills: List[str] = parsed_resume.get("all_skills", [])
    resume_skills_text = skills_to_text(parsed_resume.get("skills", {}))
    resume_raw = parsed_resume.get("raw_text", "")
    resume_doc = (resume_skills_text + " " + resume_raw).strip()

    # ── TF-IDF similarity ──────────────────────────────────────────────────────
    job_docs = [_job_to_document(j) for j in jobs]

    # Guard: if resume_doc is empty, skip TF-IDF
    if resume_doc.strip():
        corpus = job_docs + [resume_doc]
        try:
            vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=5000,
                min_df=1,
            )
            tfidf_matrix = vectorizer.fit_transform(corpus)
            resume_vec = tfidf_matrix[-1]
            job_vecs = tfidf_matrix[:-1]
            tfidf_scores = cosine_similarity(resume_vec, job_vecs).flatten()
        except Exception:
            tfidf_scores = np.zeros(len(jobs))
    else:
        tfidf_scores = np.zeros(len(jobs))

    # ── Per-job scoring ────────────────────────────────────────────────────────
    results: List[Dict] = []
    for idx, job in enumerate(jobs):
        required = job.get("required_skills", [])
        skill_score = _skill_match_score(resume_skills, required)
        tfidf_score = float(tfidf_scores[idx])

        combined = SKILL_MATCH_WEIGHT * skill_score + TFIDF_WEIGHT * tfidf_score
        match_pct = round(combined * 100, 1)

        matching, missing = _get_matching_and_missing(resume_skills, required)

        results.append(
            {
                "job_id": job.get("id"),
                "title": job.get("title", ""),
                "company": job.get("company", ""),
                "location": job.get("location", ""),
                "salary_range": job.get("salary_range", ""),
                "job_type": job.get("job_type", "Full-time"),
                "experience_required": job.get("experience_required", 0),
                "required_skills": required,
                "nice_to_have_skills": job.get("nice_to_have_skills", []),
                "description": job.get("description", ""),
                "match_score": match_pct,
                "matching_skills": matching,
                "missing_skills": missing,
                "skill_coverage": round(skill_score * 100, 1),
            }
        )

    # Sort by match score descending
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results[:top_n]
