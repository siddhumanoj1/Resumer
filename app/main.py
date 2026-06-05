from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api import candidates, chat, jobs, resumes, scoring
from app.config import get_settings
from app.database import Base, engine


settings = get_settings()


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version="1.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(resumes.router)
    app.include_router(jobs.router)
    app.include_router(chat.router)
    app.include_router(candidates.router)
    app.include_router(scoring.router)

    @app.on_event("startup")
    def create_tables() -> None:
        with engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        Base.metadata.create_all(bind=engine)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
