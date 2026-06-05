from app.models.candidate import Candidate
from app.services.scoring import recommendation_for_score


def generate_interview_questions(candidate: Candidate, role: str | None = None) -> list[str]:
    skills = [skill.skill_name for skill in candidate.skills[:5]]
    target = role or candidate.current_role or "the target role"
    questions = [f"Walk me through a project where you used {skill} for {target}." for skill in skills]
    questions.append("Describe a production issue you debugged and how you prevented it from recurring.")
    questions.append("How do you decide between speed, reliability, and maintainability in a backend system?")
    return questions[:8]


def resume_improvement_suggestions(candidate: Candidate) -> list[str]:
    suggestions = []
    if not candidate.resume_text or len(candidate.resume_text) < 1200:
        suggestions.append("Add more detail on responsibilities, impact, metrics, and project outcomes.")
    if not candidate.skills:
        suggestions.append("Add a dedicated skills section with exact tools, frameworks, and cloud platforms.")
    if not candidate.projects:
        suggestions.append("Include project descriptions with the problem, architecture, tools, and measurable result.")
    if not candidate.linkedin and not candidate.github:
        suggestions.append("Add LinkedIn or GitHub links to make verification and portfolio review easier.")
    return suggestions or ["Resume is structured well. Add quantified impact where possible."]


def shortlist_email(candidate: Candidate) -> str:
    name = candidate.name or "Candidate"
    recommendation = recommendation_for_score(round(candidate.resume_score or 0))
    return (
        f"Subject: Interview Shortlist Update\n\n"
        f"Hi {name},\n\n"
        f"Congratulations! You have been shortlisted for the next stage of our hiring process. "
        f"Your profile was evaluated as a {recommendation}. Our recruiting team will contact you with next steps.\n\n"
        f"Best regards,\nRecruiting Team"
    )
