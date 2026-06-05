import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from app.models.candidate import Candidate


TECHNICAL_WEIGHT = 0.40
EXPERIENCE_WEIGHT = 0.30
EDUCATION_WEIGHT = 0.15
PROJECT_WEIGHT = 0.15


@dataclass(frozen=True)
class ScoreBreakdown:
    overall_score: int
    skill_score: int
    experience_score: int
    education_score: int
    project_score: int
    reasoning: str


def extract_required_skills(job_description: str) -> set[str]:
    known = {
        "python",
        "fastapi",
        "django",
        "flask",
        "langchain",
        "openai",
        "claude",
        "rag",
        "aws",
        "docker",
        "kubernetes",
        "postgresql",
        "pgvector",
        "sql",
        "pandas",
        "numpy",
        "react",
        "typescript",
        "machine learning",
        "nlp",
    }
    lowered = job_description.lower()
    return {skill for skill in known if re.search(rf"\b{re.escape(skill)}\b", lowered)}


def extract_required_years(job_description: str) -> float | None:
    match = re.search(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", job_description, flags=re.IGNORECASE)
    return float(match.group(1)) if match else None


def score_candidate(candidate: "Candidate", job_description: str) -> ScoreBreakdown:
    required_skills = extract_required_skills(job_description)
    candidate_skills = {skill.skill_name.lower() for skill in candidate.skills}

    if required_skills:
        matched = required_skills.intersection(candidate_skills)
        skill_score = round(len(matched) / len(required_skills) * 100)
    else:
        matched = set()
        skill_score = 70 if candidate_skills else 30

    required_years = extract_required_years(job_description)
    candidate_years = candidate.experience or 0
    if required_years:
        experience_score = min(100, round(candidate_years / required_years * 100))
    else:
        experience_score = min(100, round(50 + candidate_years * 8))

    education_terms = {"bachelor", "master", "b.tech", "m.tech", "phd", "computer", "engineering", "science"}
    education_text = f"{candidate.degree or ''} {candidate.college or ''}".lower()
    jd_lower = job_description.lower()
    education_needed = any(term in jd_lower for term in education_terms)
    education_score = 85 if education_text.strip() and education_needed else 70 if education_text.strip() else 45

    project_text = " ".join([f"{project.project_name} {project.description}" for project in candidate.projects]).lower()
    project_hits = sum(1 for skill in required_skills if skill in project_text)
    project_score = min(100, 50 + project_hits * 20) if candidate.projects else 35

    overall = round(
        skill_score * TECHNICAL_WEIGHT
        + experience_score * EXPERIENCE_WEIGHT
        + education_score * EDUCATION_WEIGHT
        + project_score * PROJECT_WEIGHT
    )
    reasoning = build_reasoning(required_skills, matched, required_years, candidate_years, overall)
    return ScoreBreakdown(overall, skill_score, experience_score, education_score, project_score, reasoning)


def build_reasoning(
    required_skills: Iterable[str],
    matched: Iterable[str],
    required_years: float | None,
    candidate_years: float,
    overall: int,
) -> str:
    required = sorted(required_skills)
    hits = sorted(matched)
    skill_part = f"Matched {len(hits)} of {len(required)} required skills"
    if hits:
        skill_part += f": {', '.join(hits)}"
    exp_part = "No explicit experience requirement found"
    if required_years is not None:
        exp_part = f"Experience: {candidate_years:g} years vs required {required_years:g} years"
    return f"{skill_part}. {exp_part}. Overall score {overall}."


def recommendation_for_score(score: int) -> str:
    if score >= 85:
        return "Strong Match"
    if score >= 70:
        return "Good Match"
    if score >= 55:
        return "Possible Match"
    return "Weak Match"
