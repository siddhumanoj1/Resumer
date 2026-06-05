from sqlalchemy import delete, text
from sqlalchemy.orm import Session

from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import Settings
from app.models.candidate import Candidate, ResumeEmbedding


class EmbeddingService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=160)

    def _client(self):
        if not self.settings.openai_api_key:
            return None
        return OpenAIEmbeddings(
            model=self.settings.embedding_model,
            api_key=self.settings.openai_api_key,
            dimensions=self.settings.embedding_dimensions,
        )

    def index_candidate(self, db: Session, candidate: Candidate) -> int:
        client = self._client()
        if client is None:
            return 0

        chunks = self.splitter.split_text(candidate.resume_text)
        vectors = client.embed_documents(chunks)
        db.execute(delete(ResumeEmbedding).where(ResumeEmbedding.candidate_id == candidate.id))
        for idx, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True)):
            db.add(ResumeEmbedding(candidate_id=candidate.id, chunk_index=idx, chunk_text=chunk, embedding=vector))
        return len(chunks)

    def search(self, db: Session, query: str, top_k: int) -> list[dict[str, object]]:
        client = self._client()
        if client is None:
            return self.keyword_search(db, query, top_k)

        query_vector = client.embed_query(query)
        vector_literal = "[" + ",".join(str(float(value)) for value in query_vector) + "]"
        sql = text(
            """
            SELECT
                c.id AS candidate_id,
                c.name,
                c.email,
                e.chunk_text,
                1 - (e.embedding <=> CAST(:query_vector AS vector)) AS similarity
            FROM resume_embeddings e
            JOIN candidates c ON c.id = e.candidate_id
            ORDER BY e.embedding <=> CAST(:query_vector AS vector)
            LIMIT :top_k
            """
        )
        rows = db.execute(sql, {"query_vector": vector_literal, "top_k": top_k}).mappings().all()
        return [dict(row) for row in rows]

    @staticmethod
    def keyword_search(db: Session, query: str, top_k: int) -> list[dict[str, object]]:
        tokens = [token.lower() for token in query.split() if len(token) > 2]
        candidates = db.query(Candidate).all()
        scored: list[tuple[int, Candidate]] = []
        for candidate in candidates:
            haystack = f"{candidate.resume_text} {' '.join(skill.skill_name for skill in candidate.skills)}".lower()
            score = sum(1 for token in tokens if token in haystack)
            if score:
                scored.append((score, candidate))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {
                "candidate_id": candidate.id,
                "name": candidate.name,
                "email": candidate.email,
                "chunk_text": candidate.resume_text[:1200],
                "similarity": score,
            }
            for score, candidate in scored[:top_k]
        ]
