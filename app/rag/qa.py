from sqlalchemy.orm import Session

from app.config import Settings
from app.prompts.rag import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT
from app.services.embeddings import EmbeddingService
from app.services.llm import LLMService


class RAGService:
    def __init__(self, settings: Settings, embeddings: EmbeddingService, llm: LLMService):
        self.settings = settings
        self.embeddings = embeddings
        self.llm = llm

    def answer(self, db: Session, question: str) -> dict[str, object]:
        hits = self.embeddings.search(db, question, self.settings.rag_top_k)
        context_parts = []
        sources = []
        for hit in hits:
            context_parts.append(
                f"Candidate: {hit.get('name') or 'Unknown'}\n"
                f"Email: {hit.get('email') or ''}\n"
                f"Evidence: {hit.get('chunk_text')}\n"
            )
            sources.append(
                {
                    "candidate_id": str(hit.get("candidate_id")),
                    "candidate_name": str(hit.get("name") or ""),
                    "similarity": str(hit.get("similarity") or ""),
                }
            )

        if not hits:
            return {"answer": "No relevant candidates were found for that query.", "sources": []}

        answer = self.llm.answer(
            RAG_SYSTEM_PROMPT,
            RAG_USER_PROMPT.format(question=question, context="\n---\n".join(context_parts)),
        )
        if "LLM credentials are not configured" in answer:
            names = ", ".join(source["candidate_name"] or source["candidate_id"] for source in sources)
            answer = f"Potential matches based on retrieval: {names}."
        return {"answer": answer, "sources": sources}
