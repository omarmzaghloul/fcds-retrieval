from typing import Annotated

from retrieval_app.course_retrieval.llm import LocalLLMError

from fastapi import APIRouter, Depends, HTTPException

from retrieval_app.course_retrieval.dependencies import (
    get_course_service,
)
from retrieval_app.course_retrieval.schemas import (
    CoursePrerequisiteRequest,
    CoursePrerequisiteResponse,
)
from retrieval_app.course_retrieval.service import CourseService


router = APIRouter()


@router.post(
    "/courses/prerequisites",
    response_model=CoursePrerequisiteResponse,
)
def get_course_prerequisites(
    body: CoursePrerequisiteRequest,
    service: Annotated[
        CourseService,
        Depends(get_course_service),
    ],
) -> CoursePrerequisiteResponse:

    try:
        return service.get_prerequisites(body.query)

    except LocalLLMError as exc:
        raise HTTPException(
            status_code=503,
            detail="The local Qwen model is unavailable.",
        ) from exc