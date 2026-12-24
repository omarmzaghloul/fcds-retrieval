from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from retrieval_app.course_retrieval_nollm.dependencies import (
    get_course_prerequisite_service,
)
from retrieval_app.course_retrieval_nollm.schemas import (
    CourseCodeRequest,
    CoursePrerequisiteResponse,
)
from retrieval_app.course_retrieval_nollm.service import (
    CoursePrerequisiteService,
)


router = APIRouter()


@router.post(
    "/courses/prerequisites/nollm",
    response_model=CoursePrerequisiteResponse,
    responses={404: {"description": "Course code was not found."}},
)
def get_course_prerequisites_by_code(
    body: CourseCodeRequest,
    service: Annotated[
        CoursePrerequisiteService,
        Depends(get_course_prerequisite_service),
    ],
) -> CoursePrerequisiteResponse:
    result = service.get_prerequisites_by_code(body.course_code)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"Course code '{body.course_code}' was not found.",
        )

    return result
