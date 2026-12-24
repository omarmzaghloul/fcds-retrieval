from pydantic import BaseModel, Field, field_validator

from retrieval_app.course_retrieval.schemas import (
    CoursePrerequisiteResponse,
)


class CourseCodeRequest(BaseModel):
    course_code: str = Field(min_length=1)

    @field_validator("course_code")
    @classmethod
    def validate_course_code(cls, course_code: str) -> str:
        course_code = course_code.strip()

        if not course_code:
            raise ValueError("Course code must not be empty.")

        return course_code


__all__ = ["CourseCodeRequest", "CoursePrerequisiteResponse"]
