from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_rag_service
from app.database import get_db
from app.models.schemas import ChatRequest, ChatResponse
from app.rag.qa import RAGService


router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    rag: RAGService = Depends(get_rag_service),
) -> dict[str, object]:
    return rag.answer(db, request.question)
