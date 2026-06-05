from sqlalchemy.orm import Session

from app.models.schemas import CandidateMatch
from app.services.repository import CandidateRepository
from app.services.scoring import recommendation_for_score, score_candidate


class MatchingService:
    def __init__(self, repository: CandidateRepository):
        self.repository = repository

    def rank_candidates(self, db: Session, job_description: str) -> list[CandidateMatch]:
        matches = []
        for candidate in self.repository.all(db):
            score = score_candidate(candidate, job_description)
            candidate.resume_score = score.overall_score
            candidate.resume_status = recommendation_for_score(score.overall_score)
            matches.append(
                CandidateMatch(
                    candidate_id=candidate.id,
                    candidate_name=candidate.name,
                    overall_score=score.overall_score,
                    skill_score=score.skill_score,
                    experience_score=score.experience_score,
                    education_score=score.education_score,
                    project_score=score.project_score,
                    reasoning=score.reasoning,
                )
            )
        db.flush()
        return sorted(matches, key=lambda match: match.overall_score, reverse=True)
