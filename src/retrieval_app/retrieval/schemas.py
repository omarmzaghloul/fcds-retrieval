from pydantic import BaseModel, Field, field_validator

from retrieval_app.core.schemas import Chunk


class RetrievalRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int | None = Field(default=None, gt=0, strict=True)

    @field_validator("query")
    @classmethod
    def validate_query(cls, query: str) -> str:
        query = query.strip()
        if not query:
            raise ValueError("query must not be empty or whitespace-only.")
        return query


class RetrievalResult(Chunk):
    score: float


class RetrievalResponse(BaseModel):
    results: list[RetrievalResult]
