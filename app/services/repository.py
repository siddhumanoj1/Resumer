from uuid import UUID

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.candidate import Candidate, CandidateProject, CandidateSkill
from app.models.schemas import CandidateExtraction
from app.utils.text import coerce_float, unique_clean


class CandidateRepository:
    def find_duplicate(self, db: Session, email: str | None, phone: str | None) -> Candidate | None:
        clauses = []
        if email:
            clauses.append(func.lower(Candidate.email) == email.lower())
        if phone:
            clauses.append(Candidate.phone == phone)
        if not clauses:
            return None
        return db.query(Candidate).filter(or_(*clauses)).first()

    def create_from_extraction(
        self,
        db: Session,
        extraction: CandidateExtraction,
        resume_text: str,
        file_name: str,
        resume_score: float = 0,
    ) -> Candidate:
        candidate = Candidate(
            name=extraction.full_name or "",
            email=str(extraction.email or "") or None,
            phone=extraction.phone or None,
            city=extraction.city or None,
            country=extraction.country or None,
            linkedin=extraction.linkedin or None,
            github=extraction.github or None,
            experience=coerce_float(extraction.years_of_experience),
            college=extraction.college or None,
            degree=extraction.highest_degree or None,
            graduation_year=extraction.graduation_year or None,
            current_company=extraction.current_company or None,
            current_role=extraction.current_role or None,
            resume_text=resume_text,
            resume_score=resume_score,
            resume_status="Parsed",
            file_name=file_name,
        )
        candidate.skills = [CandidateSkill(skill_name=skill) for skill in unique_clean(extraction.skills)]
        candidate.projects = self._project_models(extraction.projects)
        db.add(candidate)
        db.flush()
        return candidate

    def all(self, db: Session) -> list[Candidate]:
        return (
            db.query(Candidate)
            .options(joinedload(Candidate.skills), joinedload(Candidate.projects))
            .order_by(Candidate.created_at.desc())
            .all()
        )

    def get(self, db: Session, candidate_id: UUID) -> Candidate | None:
        return (
            db.query(Candidate)
            .options(joinedload(Candidate.skills), joinedload(Candidate.projects))
            .filter(Candidate.id == candidate_id)
            .first()
        )

    def top(self, db: Session, limit: int = 10) -> list[Candidate]:
        return (
            db.query(Candidate)
            .options(joinedload(Candidate.skills), joinedload(Candidate.projects))
            .order_by(Candidate.resume_score.desc(), Candidate.created_at.desc())
            .limit(limit)
            .all()
        )

    def search_by_skill(self, db: Session, skill: str) -> list[Candidate]:
        return (
            db.query(Candidate)
            .join(CandidateSkill)
            .options(joinedload(Candidate.skills), joinedload(Candidate.projects))
            .filter(func.lower(CandidateSkill.skill_name).contains(skill.lower()))
            .order_by(Candidate.resume_score.desc())
            .all()
        )

    @staticmethod
    def _project_models(projects: list[dict[str, str] | str]) -> list[CandidateProject]:
        models: list[CandidateProject] = []
        for project in projects:
            if isinstance(project, dict):
                name = project.get("project_name") or project.get("name") or "Project"
                description = project.get("description") or ""
            else:
                name = str(project)
                description = ""
            models.append(CandidateProject(project_name=name[:255], description=description))
        return models
