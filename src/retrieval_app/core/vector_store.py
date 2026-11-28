from pathlib import Path

from qdrant_client import QdrantClient, models

from retrieval_app.core.schemas import Chunk


class VectorStore:
    def __init__(self, path: Path, collection_name: str, dimension: int):
        self.client = QdrantClient(
            path=str(path),
            force_disable_check_same_thread=True,
        )
        self.collection_name = collection_name
        self.dimension = dimension

    def collection_exists(self) -> bool:
        return self.client.collection_exists(self.collection_name)

    def recreate_collection(self) -> None:
        if self.collection_exists():
            self.client.delete_collection(self.collection_name)

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=models.VectorParams(
                size=self.dimension,
                distance=models.Distance.COSINE,
            ),
        )

    def insert_chunks(
        self, chunks: list[Chunk], embeddings: list[list[float]]
    ) -> None:
        
        points = [
            models.PointStruct(
                id=index,
                vector=vector,
                payload=chunk.model_dump(),
            )
            for index, (chunk, vector) in enumerate(
                zip(chunks, embeddings, strict=True), start=1
            )
        ]

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

    def search(
        self, query_vector: list[float], top_k: int
    ) -> list[models.ScoredPoint]:
        
        return self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
        ).points

    def close(self) -> None:
        self.client.close()