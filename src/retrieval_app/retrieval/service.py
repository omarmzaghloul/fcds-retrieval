from retrieval_app.core.embeddings import EmbeddingModel
from retrieval_app.core.vector_store import VectorStore
from retrieval_app.retrieval.schemas import RetrievalResult


class RetrievalService:
    def __init__(self, embeddings: EmbeddingModel, vector_store: VectorStore) -> None:
        self.embeddings = embeddings
        self.vector_store = vector_store

    def retrieve(self, query: str, top_k: int) -> list[RetrievalResult]:
        vector = self.embeddings.embed_query(query)
        points = self.vector_store.search(vector, top_k)
        return [
            RetrievalResult.model_validate(
                {**(point.payload or {}), "score": point.score}
            )
            for point in points
        ]
