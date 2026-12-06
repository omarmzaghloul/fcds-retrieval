from fastapi import Request

from retrieval_app.course_retrieval.service import CourseService


def get_course_service(request: Request) -> CourseService:
    return request.app.state.course_service