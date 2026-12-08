"""HTTP API for the help-centre bot."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .answer import Answer, ClaudeWriter, Writer, generated_answer, quoted_answer
from .chunking import load_passages
from .config import Settings
from .retrieval import Bm25Index


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=500)


class Source(BaseModel):
    article: str
    heading: str
    file: str
    score: float


class AskResponse(BaseModel):
    answer: str
    mode: Literal["quoted", "generated", "not_found"]
    sources: list[Source]
    related: list[str]


def to_response(result: Answer) -> AskResponse:
    return AskResponse(
        answer=result.answer,
        mode=result.mode,
        related=result.related,
        sources=[
            Source(article=h.passage.article, heading=h.passage.heading, file=h.passage.source, score=h.score)
            for h in result.sources
        ],
    )


def create_app(settings: Settings | None = None, writer: Writer | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.index = Bm25Index(load_passages(settings.content_dir))
        app.state.writer = writer or (
            ClaudeWriter(settings.anthropic_api_key, settings.anthropic_model) if settings.anthropic_api_key else None
        )
        yield

    app = FastAPI(
        title="Tögrög Wallet help bot",
        description="Answers customer questions from the help centre, with sources.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["GET", "POST"], allow_headers=["*"]
    )

    @app.get("/health")
    def health(request: Request) -> dict[str, object]:
        return {
            "status": "ok",
            "passages": len(request.app.state.index.passages),
            "mode": "generated" if request.app.state.writer else "quoted",
        }

    @app.get("/topics")
    def topics(request: Request) -> list[dict[str, str]]:
        return [{"article": p.article, "heading": p.heading} for p in request.app.state.index.passages]

    @app.post("/ask")
    async def ask(body: AskRequest, request: Request) -> AskResponse:
        question = body.question.strip()
        hits = request.app.state.index.search(question, settings.top_k)
        current_writer: Writer | None = request.app.state.writer
        if current_writer is None:
            return to_response(quoted_answer(question, hits, settings.min_score))
        return to_response(await generated_answer(question, hits, settings.min_score, current_writer))

    return app


app = create_app()
