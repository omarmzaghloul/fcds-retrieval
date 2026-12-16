import re

from retrieval_app.course_retrieval.llm import CourseLLM
from retrieval_app.course_retrieval.repository import CourseRepository
from retrieval_app.course_retrieval.schemas import (
    CourseInfo,
    CoursePrerequisiteResponse,
    PrerequisiteInfo,
)


class CourseService:
    def __init__(
        self,
        repository: CourseRepository,
        llm: CourseLLM,
    ) -> None:
        self.repository = repository
        self.llm = llm

    def get_prerequisites(
        self,
        query: str,
    ) -> CoursePrerequisiteResponse:

        # 1. Retrieve the official course catalog.
        catalog = self.repository.get_course_catalog()

        if not catalog:
            raise RuntimeError("The course catalog is empty.")

        # 2. Ask Qwen to identify the intent and course.
        intent = self.llm.identify_course(
            query=query,
            catalog=catalog,
        )

        # 3. Handle unrelated questions.
        if intent.intent != "get_prerequisites":
            return CoursePrerequisiteResponse(
                status="unsupported",
            )

        # Prefer an explicit course name or code over the model's guess.
        matches = self._find_course_matches(query, catalog)

        if len(matches) > 1:
            return CoursePrerequisiteResponse(
                status="clarification_needed",
            )

        if not matches:
            return CoursePrerequisiteResponse(
                status="clarification_needed",
            )

        course = matches[0]

        # Retrieve prerequisites only for a course explicitly named by the user.
        prerequisite_rows = self.repository.get_prerequisites(
            course_code=course["course_code"],
        )

        prerequisites = [
            PrerequisiteInfo.model_validate(row)
            for row in prerequisite_rows
        ]

        return CoursePrerequisiteResponse(
            status="answered",
            course=CourseInfo.model_validate(course),
            prerequisites=prerequisites,
        )

    @staticmethod
    def _normalize(text: str) -> str:
        return " ".join(re.findall(r"\w+", text.casefold()))

    @classmethod
    def _find_course_matches(
        cls,
        query: str,
        catalog: list[dict],
    ) -> list[dict]:
        normalized_query = f" {cls._normalize(query)} "
        matches = [
            course
            for course in catalog
            if (
                f" {cls._normalize(course['course_name'])} "
                in normalized_query
                or f" {cls._normalize(course['course_code'])} "
                in normalized_query
            )
        ]

        # A shorter title may appear inside a more specific course title.
        return [
            course
            for course in matches
            if not any(
                course is not other
                and cls._normalize(course["course_name"])
                in cls._normalize(other["course_name"])
                for other in matches
            )
        ]