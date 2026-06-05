from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies import get_embedding_service, get_llm_service, get_repository, get_sheets_service
from app.config import Settings, get_settings
from app.database import get_db
from app.models.schemas import UploadResumeResponse
from app.services.embeddings import EmbeddingService
from app.services.google_sheets import GoogleSheetsService
from app.services.llm import LLMService
from app.services.repository import CandidateRepository
from app.services.text_extractor import SUPPORTED_EXTENSIONS, extract_text_from_file


router = APIRouter(tags=["resumes"])


@router.post("/upload-resume", response_model=UploadResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
    repository: CandidateRepository = Depends(get_repository),
    llm: LLMService = Depends(get_llm_service),
    embeddings: EmbeddingService = Depends(get_embedding_service),
    sheets: GoogleSheetsService = Depends(get_sheets_service),
) -> UploadResumeResponse:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX resumes are supported")

    content = await file.read()
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB limit")

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4()}{suffix}"
    path = settings.upload_dir / safe_name
    path.write_bytes(content)

    resume_text = extract_text_from_file(path)
    if not resume_text:
        raise HTTPException(status_code=422, detail="Could not extract text from resume")

    extraction = llm.extract_candidate(resume_text)
    duplicate = repository.find_duplicate(db, str(extraction.email or "") or None, extraction.phone or None)
    if duplicate:
        return UploadResumeResponse(
            candidate_id=duplicate.id,
            file_name=duplicate.file_name or file.filename or safe_name,
            upload_date=duplicate.created_at,
            duplicate_warning=f"Possible duplicate of candidate {duplicate.id}; existing record was returned.",
        )

    candidate = repository.create_from_extraction(
        db=db,
        extraction=extraction,
        resume_text=resume_text,
        file_name=file.filename or safe_name,
        resume_score=0,
    )
    embeddings.index_candidate(db, candidate)
    sheets.update_google_sheet(candidate, extraction.model_dump())
    db.commit()
    db.refresh(candidate)

    return UploadResumeResponse(
        candidate_id=candidate.id,
        file_name=candidate.file_name or safe_name,
        upload_date=candidate.created_at,
        duplicate_warning=f"Possible duplicate of candidate {duplicate.id}" if duplicate else None,
    )
