from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from retrieval_app.core.config import Settings
from retrieval_app.core.embeddings import EmbeddingModel
from retrieval_app.core.vector_store import VectorStore
from retrieval_app.retrieval.router import router
from retrieval_app.retrieval.service import RetrievalService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    settings = Settings()
    embeddings = EmbeddingModel(settings.embedding_model)
    store = VectorStore(
        settings.qdrant_path, settings.qdrant_collection, embeddings.dimension
    )
    try:
        if not store.collection_exists():
            raise RuntimeError(
                f"Qdrant collection '{settings.qdrant_collection}' does not exist. "
                "Run python -m retrieval_app.ingestion.cli before starting the API."
            )
        app.state.settings = settings
        app.state.retrieval_service = RetrievalService(embeddings, store)
        yield
    finally:
        store.close()


app = FastAPI(title="FCDS Retrieval Service", lifespan=lifespan)
app.include_router(router)
