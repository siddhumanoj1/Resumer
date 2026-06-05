from types import SimpleNamespace

from app.services.scoring import extract_required_skills, extract_required_years, recommendation_for_score, score_candidate


def test_extract_required_skills_and_years():
    jd = "Need 3+ years Python, FastAPI, AWS, Docker and PostgreSQL."
    assert extract_required_years(jd) == 3
    assert {"python", "fastapi", "aws", "docker", "postgresql"} <= extract_required_skills(jd)


def test_score_candidate_prefers_matching_skills():
    candidate = SimpleNamespace(
        skills=[SimpleNamespace(skill_name="Python"), SimpleNamespace(skill_name="FastAPI"), SimpleNamespace(skill_name="AWS")],
        projects=[SimpleNamespace(project_name="API", description="FastAPI service on AWS")],
        experience=4,
        degree="B.Tech Computer Science",
        college="Example Institute",
    )
    result = score_candidate(candidate, "Python FastAPI AWS Docker role with 3+ years experience")
    assert result.overall_score >= 75
    assert result.skill_score >= 75


def test_recommendation_for_score():
    assert recommendation_for_score(90) == "Strong Match"
    assert recommendation_for_score(72) == "Good Match"
    assert recommendation_for_score(58) == "Possible Match"
    assert recommendation_for_score(40) == "Weak Match"
