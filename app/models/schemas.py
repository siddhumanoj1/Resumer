from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class CandidateExtraction(BaseModel):
    full_name: str | None = ""
    email: EmailStr | str | None = ""
    phone: str | None = ""
    city: str | None = ""
    country: str | None = ""
    linkedin: str | None = ""
    github: str | None = ""
    highest_degree: str | None = ""
    college: str | None = ""
    graduation_year: str | None = ""
    years_of_experience: float | str | None = ""
    current_company: str | None = ""
    current_role: str | None = ""
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    projects: list[dict[str, str] | str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)


class CandidateSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str | None
    email: str | None
    phone: str | None
    city: str | None
    country: str | None
    current_company: str | None
    current_role: str | None
    experience: float | None
    resume_score: float
    resume_status: str
    created_at: datetime


class CandidateDetail(CandidateSummary):
    linkedin: str | None
    github: str | None
    college: str | None
    degree: str | None
    graduation_year: str | None
    recruiter_notes: str
    file_name: str | None
    skills: list[str]
    projects: list[dict[str, str]]


class UploadResumeResponse(BaseModel):
    candidate_id: UUID
    file_name: str
    upload_date: datetime
    duplicate_warning: str | None = None


class JobDescriptionRequest(BaseModel):
    job_description: str = Field(min_length=20)


class CandidateMatch(BaseModel):
    candidate_id: UUID
    candidate_name: str | None
    overall_score: int
    skill_score: int
    experience_score: int
    education_score: int
    project_score: int
    reasoning: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=3)


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict[str, str]]


class ScoringResult(BaseModel):
    overall_score: int
    recommendation: str
    strengths: list[str]
    weaknesses: list[str]
    interview_questions: list[str]


class CompareRequest(BaseModel):
    candidate_a_id: UUID
    candidate_b_id: UUID
    job_description: str | None = None
