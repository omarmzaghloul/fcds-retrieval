from typing import Literal

from pydantic import BaseModel, Field, field_validator


class CoursePrerequisiteRequest(BaseModel):
    query: str = Field(min_length=1)

    @field_validator("query")
    @classmethod
    def validate_query(cls, query: str) -> str:
        query = query.strip()

        if not query:
            raise ValueError("Query must not be empty.")

        return query


class CourseInfo(BaseModel):
    course_code: str
    course_name: str


class PrerequisiteInfo(BaseModel):
    course_code: str
    course_name: str


class CoursePrerequisiteResponse(BaseModel):
    status: Literal[
        "answered",
        "clarification_needed",
        "unsupported",
    ]

    course: CourseInfo | None = None
    prerequisites: list[PrerequisiteInfo] = Field(default_factory=list)


class CourseIntent(BaseModel):
    """Structured output expected from the course-identification LLM."""

    intent: Literal[
        "get_prerequisites",
        "other",
    ]

    course_code: str | None = None
    clarification_question: str | None = None