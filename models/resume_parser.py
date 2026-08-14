import re
from typing import Dict, List, Optional, Any

from models.skill_extractor import extract_skills, get_all_skills_flat


# ─── Regex patterns ────────────────────────────────────────────────────────────

EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
)

PHONE_RE = re.compile(
    r"(?<!\d)"
    r"(\+?\d{1,3}[\s\-.]?)?"          # optional country code
    r"(\(?\d{2,4}\)?[\s\-.]?)"        # area code
    r"\d{3,4}[\s\-.]?\d{3,4}"
    r"(?!\d)"
)

# Matches lines that look like a person's name (2-4 capitalised words, no digits)
NAME_RE = re.compile(
    r"^([A-Z][a-zA-Z'-]+(?:\s+[A-Z][a-zA-Z'-]+){1,3})$"
)

# Section heading keywords
SECTION_PATTERNS = {
    "education": re.compile(
        r"(education|academic|qualification|degree|university|college|school)", re.I
    ),
    "experience": re.compile(
        r"(experience|employment|work history|career|professional background|positions)", re.I
    ),
    "skills": re.compile(
        r"(skills|technical skills|core competencies|competencies|expertise|proficiencies)", re.I
    ),
    "summary": re.compile(
        r"(summary|objective|profile|about me|professional summary)", re.I
    ),
    "projects": re.compile(
        r"(projects|project experience|portfolio)", re.I
    ),
    "certifications": re.compile(
        r"(certification|certificates|licen[cs]e|accreditation)", re.I
    ),
}

YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
DURATION_RE = re.compile(
    r"(\d+)\s*(?:\+)?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience)?", re.I
)
DATE_RANGE_RE = re.compile(
    r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?"
    r"((?:19|20)\d{2})"
    r"\s*[-–—to]+\s*"
    r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?"
    r"((?:19|20)\d{2}|present|current|now)",
    re.I,
)

DEGREE_RE = re.compile(
    r"(b\.?sc\.?|b\.?s\.?|b\.?tech\.?|b\.?e\.?|bachelor|"
    r"m\.?sc\.?|m\.?s\.?|m\.?tech\.?|m\.?e\.?|master|mba|"
    r"ph\.?d\.?|doctor|associate|diploma|certificate)",
    re.I,
)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _split_into_sections(text: str) -> Dict[str, str]:
    """Split resume text into labelled sections."""
    lines = text.splitlines()
    sections: Dict[str, str] = {"header": "", "body": ""}
    current_section = "header"
    current_lines: List[str] = []
    section_contents: Dict[str, List[str]] = {"header": []}

    for line in lines:
        stripped = line.strip()
        matched_section = None
        for sec_name, pattern in SECTION_PATTERNS.items():
            if pattern.search(stripped) and len(stripped) < 60:
                matched_section = sec_name
                break

        if matched_section:
            section_contents[current_section] = current_lines[:]
            current_section = matched_section
            current_lines = []
        else:
            current_lines.append(line)

    section_contents[current_section] = current_lines[:]
    return {k: "\n".join(v) for k, v in section_contents.items()}


def _extract_name(text: str) -> str:
    """Heuristically extract a name from the first few lines."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for line in lines[:8]:
        # Skip lines with email/phone indicators
        if "@" in line or re.search(r"\d{7,}", line):
            continue
        match = NAME_RE.match(line)
        if match:
            return match.group(1)
    return ""


def _extract_email(text: str) -> str:
    match = EMAIL_RE.search(text)
    return match.group(0) if match else ""


def _extract_phone(text: str) -> str:
    match = PHONE_RE.search(text)
    return match.group(0).strip() if match else ""


def _extract_education(section_text: str) -> List[Dict[str, str]]:
    """Extract education entries from the education section."""
    entries: List[Dict[str, str]] = []
    lines = [l.strip() for l in section_text.splitlines() if l.strip()]
    current: Dict[str, str] = {}

    for line in lines:
        degree_m = DEGREE_RE.search(line)
        year_m = YEAR_RE.search(line)

        if degree_m:
            if current:
                entries.append(current)
            current = {"degree": line, "year": ""}
        elif year_m and current:
            current["year"] = year_m.group(0)
        elif current and not current.get("institution"):
            # The line after degree is likely the institution
            current["institution"] = line

    if current:
        entries.append(current)

    return entries


def _extract_experience_entries(section_text: str) -> List[Dict[str, str]]:
    """Extract job experience entries from the experience section."""
    entries: List[Dict[str, str]] = []
    lines = [l.strip() for l in section_text.splitlines() if l.strip()]
    current: Dict[str, Any] = {}

    for line in lines:
        date_m = DATE_RANGE_RE.search(line)
        if date_m:
            if current:
                entries.append(current)
            current = {
                "title": "",
                "company": "",
                "start": date_m.group(2),
                "end": date_m.group(4),
                "description": "",
            }
        elif current:
            if not current["title"]:
                current["title"] = line
            elif not current["company"]:
                current["company"] = line
            else:
                current["description"] = (current["description"] + " " + line).strip()
        else:
            # Before any date range found, assume first non-empty line is a job title
            if line:
                current = {"title": line, "company": "", "start": "", "end": "", "description": ""}

    if current:
        entries.append(current)

    return entries


def _calculate_years_of_experience(text: str) -> float:
    """Estimate years of experience from the text."""
    # Direct mention ("5+ years of experience")
    direct = DURATION_RE.findall(text)
    if direct:
        return max(float(y) for y in direct)

    # Count distinct date ranges
    ranges = DATE_RANGE_RE.findall(text)
    total_years = 0.0
    for _, start_yr, _, end_val in ranges:
        try:
            start = int(start_yr)
        except ValueError:
            continue
        end_str = end_val.lower()
        if end_str in ("present", "current", "now"):
            import datetime
            end = datetime.datetime.now().year
        else:
            try:
                end = int(end_val)
            except ValueError:
                continue
        total_years += max(0, end - start)

    return round(total_years, 1)


def _calculate_resume_score(parsed: Dict) -> int:
    """Score a resume 0-100 based on completeness and richness."""
    score = 0

    # Contact info (20 pts)
    if parsed.get("name"):
        score += 8
    if parsed.get("email"):
        score += 6
    if parsed.get("phone"):
        score += 6

    # Skills (30 pts)
    all_skills = parsed.get("all_skills", [])
    n_skills = len(all_skills)
    if n_skills >= 20:
        score += 30
    elif n_skills >= 10:
        score += 20
    elif n_skills >= 5:
        score += 12
    elif n_skills > 0:
        score += 6

    # Experience (25 pts)
    yoe = parsed.get("years_of_experience", 0)
    if yoe >= 5:
        score += 25
    elif yoe >= 3:
        score += 18
    elif yoe >= 1:
        score += 10
    elif yoe > 0:
        score += 5

    # Education (15 pts)
    if parsed.get("education"):
        score += 15

    # Summary / objective (10 pts)
    if len(parsed.get("raw_text", "")) > 300:
        score += 10

    return min(score, 100)


def _generate_suggestions(parsed: Dict) -> List[str]:
    """Return a list of actionable resume improvement suggestions."""
    suggestions: List[str] = []

    if not parsed.get("name"):
        suggestions.append("Add your full name prominently at the top of the resume.")
    if not parsed.get("email"):
        suggestions.append("Include a professional email address.")
    if not parsed.get("phone"):
        suggestions.append("Add a contact phone number.")

    n_skills = len(parsed.get("all_skills", []))
    if n_skills < 5:
        suggestions.append("List more technical and soft skills to improve visibility.")
    elif n_skills < 10:
        suggestions.append("Consider adding more specific skills (frameworks, tools, languages).")

    if not parsed.get("education"):
        suggestions.append("Add an Education section with your degrees and institutions.")

    yoe = parsed.get("years_of_experience", 0)
    if yoe == 0:
        suggestions.append("Include dates in your work experience entries (e.g., Jan 2020 – Present).")

    categorized = parsed.get("skills", {})
    if "Machine Learning & AI" not in categorized and "Data Science & Analytics" not in categorized:
        suggestions.append(
            "Consider adding AI/ML or data skills if relevant to your target roles."
        )
    if "Cloud & DevOps" not in categorized:
        suggestions.append("Cloud skills (AWS, Azure, GCP, Docker) are in high demand — add them if applicable.")

    if len(parsed.get("raw_text", "")) < 200:
        suggestions.append("Your resume appears short. Add more detail about your responsibilities and achievements.")

    return suggestions


# ─── Main parser ──────────────────────────────────────────────────────────────

def parse_resume(text: str) -> Dict[str, Any]:
    """
    Parse raw resume text and return a structured dictionary.

    Keys:
        name, email, phone,
        skills (categorised dict), all_skills (flat list),
        experience (list of entries), years_of_experience,
        education (list of entries),
        resume_score, suggestions,
        raw_text
    """
    if not text:
        return {
            "name": "", "email": "", "phone": "",
            "skills": {}, "all_skills": [],
            "experience": [], "years_of_experience": 0,
            "education": [],
            "resume_score": 0, "suggestions": [],
            "raw_text": "",
        }

    sections = _split_into_sections(text)

    name = _extract_name(text)
    email = _extract_email(text)
    phone = _extract_phone(text)

    skills_section = sections.get("skills", "")
    skills_text = skills_section if skills_section.strip() else text
    categorized_skills = extract_skills(skills_text)
    # Also scan full text to catch skills mentioned outside the skills section
    full_skills = extract_skills(text)
    for cat, skill_list in full_skills.items():
        existing = set(categorized_skills.get(cat, []))
        existing.update(skill_list)
        categorized_skills[cat] = sorted(existing)

    all_skills = get_all_skills_flat(text)

    exp_section = sections.get("experience", "")
    experience_entries = _extract_experience_entries(exp_section) if exp_section.strip() else []
    years_of_experience = _calculate_years_of_experience(text)

    edu_section = sections.get("education", "")
    education_entries = _extract_education(edu_section) if edu_section.strip() else []

    parsed = {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": categorized_skills,
        "all_skills": all_skills,
        "experience": experience_entries,
        "years_of_experience": years_of_experience,
        "education": education_entries,
        "raw_text": text,
    }

    parsed["resume_score"] = _calculate_resume_score(parsed)
    parsed["suggestions"] = _generate_suggestions(parsed)

    return parsed
