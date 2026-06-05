from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.candidate import Candidate
from app.models.schemas import CandidateDetail, CandidateSummary
from app.services.bonus import generate_interview_questions, resume_improvement_suggestions, shortlist_email
from app.services.repository import CandidateRepository
from app.api.dependencies import get_repository


router = APIRouter(tags=["candidates"])


def serialize_detail(candidate: Candidate) -> CandidateDetail:
    return CandidateDetail(
        id=candidate.id,
        name=candidate.name,
        email=candidate.email,
        phone=candidate.phone,
        city=candidate.city,
        country=candidate.country,
        current_company=candidate.current_company,
        current_role=candidate.current_role,
        experience=candidate.experience,
        resume_score=candidate.resume_score,
        resume_status=candidate.resume_status,
        created_at=candidate.created_at,
        linkedin=candidate.linkedin,
        github=candidate.github,
        college=candidate.college,
        degree=candidate.degree,
        graduation_year=candidate.graduation_year,
        recruiter_notes=candidate.recruiter_notes,
        file_name=candidate.file_name,
        skills=[skill.skill_name for skill in candidate.skills],
        projects=[{"project_name": project.project_name, "description": project.description} for project in candidate.projects],
    )


@router.get("/candidates", response_model=list[CandidateSummary])
def get_candidates(
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> list[Candidate]:
    return repository.all(db)


@router.get("/candidate/{candidate_id}", response_model=CandidateDetail)
def get_candidate(
    candidate_id: UUID,
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> CandidateDetail:
    candidate = repository.get(db, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return serialize_detail(candidate)


@router.get("/top-candidates", response_model=list[CandidateSummary])
def top_candidates(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> list[Candidate]:
    return repository.top(db, limit)


@router.get("/search", response_model=list[CandidateSummary])
def search_candidates(
    skill: str = Query(min_length=1),
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> list[Candidate]:
    return repository.search_by_skill(db, skill)


@router.get("/candidate/{candidate_id}/interview-questions")
def interview_questions(
    candidate_id: UUID,
    role: str | None = None,
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> dict[str, list[str]]:
    candidate = repository.get(db, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return {"interview_questions": generate_interview_questions(candidate, role)}


@router.get("/candidate/{candidate_id}/resume-suggestions")
def resume_suggestions(
    candidate_id: UUID,
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> dict[str, list[str]]:
    candidate = repository.get(db, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return {"suggestions": resume_improvement_suggestions(candidate)}


@router.get("/candidate/{candidate_id}/shortlist-email")
def email_shortlist(
    candidate_id: UUID,
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> dict[str, str]:
    candidate = repository.get(db, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return {"email": shortlist_email(candidate)}
