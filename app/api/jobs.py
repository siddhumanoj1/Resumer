from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_matching_service
from app.database import get_db
from app.models.schemas import CandidateMatch, JobDescriptionRequest
from app.services.matching import MatchingService


router = APIRouter(tags=["jobs"])


@router.post("/upload-jd", response_model=list[CandidateMatch])
def upload_job_description(
    request: JobDescriptionRequest,
    db: Session = Depends(get_db),
    matching: MatchingService = Depends(get_matching_service),
) -> list[CandidateMatch]:
    matches = matching.rank_candidates(db, request.job_description)
    db.commit()
    return matches
