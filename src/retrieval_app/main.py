from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from retrieval_app.core.config import Settings
from retrieval_app.core.embeddings import EmbeddingModel
from retrieval_app.core.vector_store import VectorStore

from retrieval_app.retrieval.router import router as retrieval_router
from retrieval_app.retrieval.service import RetrievalService

from retrieval_app.course_retrieval.router import router as course_router
from retrieval_app.course_retrieval.llm import CourseLLM
from retrieval_app.course_retrieval.repository import CourseRepository
from retrieval_app.course_retrieval.service import CourseService

from retrieval_app.course_retrieval_nollm.repository import (
    CoursePrerequisiteRepository,
)
from retrieval_app.course_retrieval_nollm.router import (
    router as course_nollm_router,
)
from retrieval_app.course_retrieval_nollm.service import (
    CoursePrerequisiteService,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:

    settings = Settings()

    # Initialize document retrieval.
    embeddings = EmbeddingModel(settings.embedding_model)

    store = VectorStore(
        settings.qdrant_path,
        settings.qdrant_collection,
        embeddings.dimension,
    )

    try:
        if not store.collection_exists():
            raise RuntimeError(
                f"Qdrant collection '{settings.qdrant_collection}' "
                "does not exist. Run the ingestion pipeline first."
            )

        app.state.settings = settings

        app.state.retrieval_service = RetrievalService(
            embeddings,
            store,
        )

        # Initialize structured SQL retrieval.
        course_repository = CourseRepository(
            settings.database_path,
        )

        course_repository.validate_database()

        course_llm = CourseLLM(
            host=settings.ollama_host,
            model=settings.ollama_model,
        )

        app.state.course_service = CourseService(
            repository=course_repository,
            llm=course_llm,
        )

        app.state.course_prerequisite_nollm_service = (
            CoursePrerequisiteService(
                CoursePrerequisiteRepository(settings.database_path),
            )
        )

        yield

    finally:
        store.close()


app = FastAPI(
    title="FCDS Retrieval Service",
    lifespan=lifespan,
)

app.include_router(retrieval_router)
app.include_router(course_router)
app.include_router(course_nollm_router)
