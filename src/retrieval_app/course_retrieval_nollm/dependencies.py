from fastapi import Request

from retrieval_app.course_retrieval_nollm.service import (
    CoursePrerequisiteService,
)


def get_course_prerequisite_service(
    request: Request,
) -> CoursePrerequisiteService:
    return request.app.state.course_prerequisite_nollm_service
