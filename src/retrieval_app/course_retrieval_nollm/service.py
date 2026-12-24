from retrieval_app.course_retrieval.schemas import (
    CourseInfo,
    CoursePrerequisiteResponse,
    PrerequisiteInfo,
)
from retrieval_app.course_retrieval_nollm.repository import (
    CoursePrerequisiteRepository,
)


class CoursePrerequisiteService:
    def __init__(self, repository: CoursePrerequisiteRepository) -> None:
        self.repository = repository

    def get_prerequisites_by_code(
        self,
        course_code: str,
    ) -> CoursePrerequisiteResponse | None:
        result = self.repository.get_course_with_prerequisites(course_code)

        if result is None:
            return None

        course, prerequisite_rows = result
        return CoursePrerequisiteResponse(
            status="answered",
            course=CourseInfo.model_validate(course),
            prerequisites=[
                PrerequisiteInfo.model_validate(row)
                for row in prerequisite_rows
            ],
        )
