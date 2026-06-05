from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_repository
from app.database import get_db
from app.models.schemas import CompareRequest, JobDescriptionRequest, ScoringResult
from app.services.llm import candidate_profile_json
from app.services.repository import CandidateRepository
from app.services.scoring import recommendation_for_score, score_candidate


router = APIRouter(tags=["scoring"])


@router.post("/candidate/{candidate_id}/score", response_model=ScoringResult)
def score_single_candidate(
    candidate_id: UUID,
    request: JobDescriptionRequest,
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> ScoringResult:
    candidate = repository.get(db, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    score = score_candidate(candidate, request.job_description)
    candidate.resume_score = score.overall_score
    candidate.resume_status = recommendation_for_score(score.overall_score)
    db.commit()

    strengths = [skill.skill_name for skill in candidate.skills if skill.skill_name.lower() in request.job_description.lower()]
    weaknesses = ["Review missing hard requirements in the job description."] if score.overall_score < 70 else []
    return ScoringResult(
        overall_score=score.overall_score,
        recommendation=recommendation_for_score(score.overall_score),
        strengths=strengths,
        weaknesses=weaknesses,
        interview_questions=[
            "Describe the most relevant project for this role.",
            "Which parts of the job description map most directly to your recent work?",
        ],
    )


@router.post("/compare-candidates")
def compare_candidates(
    request: CompareRequest,
    db: Session = Depends(get_db),
    repository: CandidateRepository = Depends(get_repository),
) -> dict[str, object]:
    candidate_a = repository.get(db, request.candidate_a_id)
    candidate_b = repository.get(db, request.candidate_b_id)
    if candidate_a is None or candidate_b is None:
        raise HTTPException(status_code=404, detail="One or both candidates were not found")

    if request.job_description:
        score_a = score_candidate(candidate_a, request.job_description)
        score_b = score_candidate(candidate_b, request.job_description)
        winner = candidate_a if score_a.overall_score >= score_b.overall_score else candidate_b
        return {
            "candidate_a": {"profile": candidate_profile_json(candidate_a), "score": score_a.overall_score},
            "candidate_b": {"profile": candidate_profile_json(candidate_b), "score": score_b.overall_score},
            "recommended_candidate": str(winner.id),
        }

    return {
        "candidate_a": candidate_profile_json(candidate_a),
        "candidate_b": candidate_profile_json(candidate_b),
        "recommended_candidate": "Provide a job_description to compute a role-specific recommendation.",
    }
