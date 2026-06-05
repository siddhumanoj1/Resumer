from app.config import get_settings
from app.rag.qa import RAGService
from app.services.embeddings import EmbeddingService
from app.services.google_sheets import GoogleSheetsService
from app.services.llm import LLMService
from app.services.matching import MatchingService
from app.services.repository import CandidateRepository


def get_repository() -> CandidateRepository:
    return CandidateRepository()


def get_llm_service() -> LLMService:
    return LLMService(get_settings())


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


def get_sheets_service() -> GoogleSheetsService:
    return GoogleSheetsService(get_settings())


def get_matching_service() -> MatchingService:
    return MatchingService(get_repository())


def get_rag_service() -> RAGService:
    settings = get_settings()
    return RAGService(settings, get_embedding_service(), get_llm_service())
